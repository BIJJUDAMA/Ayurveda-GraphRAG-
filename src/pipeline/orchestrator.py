import os
from dotenv import load_dotenv
from src.utils.neo4j_client import Neo4jClient
from src.pipeline.symptom_processor import SymptomProcessor
from src.retrieval.grayu_retriever import GrayuRetriever
from src.retrieval.bodhi_retriever import BodhiRetriever
from src.reasoning.ranking_engine import RankingEngine

load_dotenv()

class DiagnosticOrchestrator:
    def __init__(self):
        self.client = Neo4jClient(
            os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            os.getenv("NEO4J_USER", "neo4j"),
            os.getenv("NEO4J_PASSWORD", "1234")
        )
        self.processor = SymptomProcessor()
        self.grayu_retriever = GrayuRetriever(self.client)
        self.bodhi_retriever = BodhiRetriever(self.client)
        self.ranking_engine = RankingEngine()

    def run_diagnosis(self, query: str):
        print(f"--- Starting Diagnostic Run for: '{query}' ---")
        
        # 1. Extract Symptoms
        symptoms = self.processor.extract_symptoms(query)
        print(f"Extracted Symptoms: {symptoms}")
        
        # 2. Independent Retrieval
        grayu_cands = self.grayu_retriever.retrieve_by_symptoms(symptoms)
        bodhi_cands = self.bodhi_retriever.retrieve_by_symptoms(symptoms)
        
        # 3. Joint Ranking
        ranked_results = self.ranking_engine.rank_results(grayu_cands, bodhi_cands, symptoms)
        
        return {
            "query": query,
            "extracted_symptoms": symptoms,
            "ranked_candidates": ranked_results
        }

    def close(self):
        self.client.close()

if __name__ == "__main__":
    orchestrator = DiagnosticOrchestrator()
    try:
        results = orchestrator.run_diagnosis("I have a high fever, severe headache, and body pain.")
        print("\n--- Final Diagnostic Ranking ---")
        for i, res in enumerate(results['ranked_candidates'][:5]):
            cand = res['candidate']
            print(f"{i+1}. {cand['name']} ({cand['labels'][0]}) | Score: {res['final_score']}")
    finally:
        orchestrator.close()
