import os
import json
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

from src.utils.neo4j_client import Neo4jClient
from src.utils.observability import SessionLogger
from src.pipeline.clinical_resolver import ClinicalEntityResolver
from src.retrieval.grayu_retriever import GrayuRetriever
from src.retrieval.bodhi_retriever import BodhiRetriever
from src.reasoning.ranking_engine import RankingEngine
from src.synthesis.similarity_engine import MultiSignalSimilarityEngine
from src.pipeline.evidence_explorer import EvidenceExplorer

load_dotenv()

class AyurvedicClinicalAgent:
    def __init__(self, logger=None):
        self.logger = logger or SessionLogger()
        self.client = Neo4jClient(
            os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            os.getenv("NEO4J_USER", "neo4j"),
            os.getenv("NEO4J_PASSWORD", "1234"),
            logger=self.logger
        )

        # Internal Engines (Wrappers for tools)
        self.resolver = ClinicalEntityResolver(self.client)
        self.grayu_retriever = GrayuRetriever(self.client)
        self.bodhi_retriever = BodhiRetriever(self.client)
        self.ranking_engine = RankingEngine(logger=self.logger)
        self.similarity_engine = MultiSignalSimilarityEngine(self.client)
        self.explorer = EvidenceExplorer(self.client)

        # Gemini Client
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env")
        self.gemini = genai.Client(api_key=api_key)
        self.model_id = "gemini-2.5-flash"
        
        # Tools list for Gemini
        self.tools = [
            self.resolve_clinical_entities,
            self.retrieve_diagnostic_evidence,
            self.rank_diagnostic_candidates,
            self.intersect_graphs_and_align,
            self.explore_evidence_chain
        ]
        
        # System Instruction
        self.system_instruction = """
        You are the Ayurvedic Evidence Synthesizer. 
        Your goal is to identify the 'Highest-Supported Candidate' based on graph evidence and produce a complete therapeutic report in a single response.
        
        MANDATORY Workflow:
        1. Resolve symptoms using 'resolve_clinical_entities'.
        2. Retrieve candidates from both graphs using 'retrieve_diagnostic_evidence'.
        3. Rank candidates using 'rank_diagnostic_candidates' to check the 'Confidence Level'.
        4. (Optional) Use 'intersect_graphs_and_align' for deep semantic verification of the top matches.
        5. Use 'explore_evidence_chain' for the highest-ranked candidate to retrieve formulations and plants.
        6. Provide the final report. Do NOT ask follow-up questions or use any interrogation tools.
        
        Confidence Gate Logic:
        - HIGH Confidence: Provide a full, detailed therapeutic report.
        - MEDIUM Confidence: Provide a summary but acknowledge that evidence is partial.
        - LOW Confidence: Explicitly state 'Insufficient Evidence' or 'Low Confidence' and avoid specific therapeutic claims.
        
        Reporting Format:
        - Primary Candidate (Name, Ayurvedic Type, Support Score, Confidence)
        - Evidence Grounding (Matching symptoms, graph cross-references)
        - Therapeutic Evidence (Retrieved from explore_evidence_chain: plants, formulations)
        - Alternative Candidates (Briefly list close competitors)
        
        Always prioritize clinical evidence over speculation. Ground every claim in retrieved graph data.
        """
        
        # Initialize Chat Session
        self.chat = self.gemini.chats.create(
            model=self.model_id,
            config=types.GenerateContentConfig(
                tools=self.tools,
                system_instruction=self.system_instruction,
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=False)
            )
        )

    # --- Tool Definitions ---

    def resolve_clinical_entities(self, query: str):
        """
        Resolves patient natural language into validated graph entities and synonyms.
        Use this first to structure the patient's symptoms before retrieval.
        """
        print("Throttling for Gemini Free Tier (15s)...")
        time.sleep(15)
        res = self.resolver.resolve_entities(query)
        self.logger.log_tool_call("resolve_clinical_entities", {"query": query}, res)
        return res

    def retrieve_diagnostic_evidence(self, resolved_entities: list[dict]):
        """
        Retrieves candidate diseases from both Ayurvedic (GRAYU) and Medical (BODHI) graphs.
        Expects the output from 'resolve_clinical_entities'.
        """
        symptoms = []
        for ent in resolved_entities:
            symptoms.append(ent.get('resolved', ''))
            if 'graph_matches' in ent:
                for match in ent['graph_matches']:
                    symptoms.append(match['name'])

        symptoms = list(set(s for s in symptoms if s))
        
        grayu_cands = self.grayu_retriever.retrieve_by_symptoms(symptoms)
        bodhi_cands = self.bodhi_retriever.retrieve_by_symptoms(symptoms)
        
        res = {
            "grayu_candidates": grayu_cands,
            "bodhi_candidates": bodhi_cands,
            "symptoms_searched": symptoms
        }
        self.logger.log_tool_call("retrieve_diagnostic_evidence", {"symptoms": symptoms}, res)
        self.logger.update_context("retrieved_evidence", res)
        return res

    def rank_diagnostic_candidates(self, grayu_candidates: list[dict], bodhi_candidates: list[dict]):
        """
        Evaluates and ranks candidates using the Confidence Gate. 
        Returns the 'Highest-Supported Candidate' and the 'Confidence Level'.
        """
        res = self.ranking_engine.rank_results(grayu_candidates, bodhi_candidates)
        self.logger.log_tool_call("rank_diagnostic_candidates", {}, res)
        return res

    def intersect_graphs_and_align(self, grayu_candidates: list[dict], bodhi_candidates: list[dict]):
        """
        Performs deep cross-graph similarity analysis for top-tier candidates.
        Use this to verify the semantic alignment of the highest-supported matches.
        """
        results = []
        # Reduced to 1x1 for Free Tier speed/quota
        for g in grayu_candidates[:1]:
            for b in bodhi_candidates[:1]:
                print("Throttling for Gemini Free Tier (15s)...")
                time.sleep(15)
                bundle = self.similarity_engine.evaluate_pair(g, b)
                results.append(bundle)
        
        self.logger.log_tool_call("intersect_graphs_and_align", {"grayu_count": len(grayu_candidates), "bodhi_count": len(bodhi_candidates)}, results)
        return results

    def explore_evidence_chain(self, candidate_id: str):
        """
        Retrieves deep graph paths, classical references, and therapeutic formulations 
        for a specific candidate. Use this to gather data for the final diagnostic report.
        """
        res = self.explorer.get_evidence_chain(candidate_id)
        self.logger.log_tool_call("explore_evidence_chain", {"candidate_id": candidate_id}, res)
        return res

    def run(self, user_input: str):
        start_time = time.time()
        
        print(f"Agent received input: {user_input}")
        self.logger.write_markdown("conversation.md", f"\nUser Input:\n\"{user_input}\"\n")
        
        print("Throttling for Gemini Free Tier (15s)...")
        time.sleep(15)
        response = self.chat.send_message(user_input)
        
        duration = time.time() - start_time
        
        self.logger.write_markdown("final_response.md", f"\nFinal Response:\n{response.text}\n")
        self.logger.write_markdown("conversation.md", f"\nOrchestrator Response:\n{response.text}\n")
        
        # Log metadata
        metadata = {
            "model_id": self.model_id,
            "duration_seconds": round(duration, 2),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        if hasattr(response, 'usage_metadata'):
            metadata["token_usage"] = {
                "prompt_token_count": response.usage_metadata.prompt_token_count,
                "candidates_token_count": response.usage_metadata.candidates_token_count,
                "total_token_count": response.usage_metadata.total_token_count
            }
            
        self.logger.log_metadata(metadata)
            
        return response.text

    def close(self):
        self.client.close()

if __name__ == "__main__":
    agent = AyurvedicClinicalAgent()
    try:
        # res = agent.run("I have a high fever and a splitting headache.")
        # print(res)
        pass
    finally:
        agent.close()
