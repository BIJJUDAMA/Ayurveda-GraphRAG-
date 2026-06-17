import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
from src.utils.neo4j_client import Neo4jClient

load_dotenv()

class Interrogator:
    def __init__(self, client: Neo4jClient):
        self.client = client
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            self.gemini_client = None
        else:
            self.gemini_client = genai.Client(api_key=api_key)

    def _get_full_symptoms(self, candidate: dict):
        """Retrieves the full list of symptoms for a candidate from its graph."""
        cid = candidate['id']
        labels = candidate.get('labels', [])
        
        if 'BODHI_S' in labels:
            cypher = """
            MATCH (s:Symptom)-[:PRESENT_IN]->(c:Condition {id: $id})
            RETURN DISTINCT s.name AS name
            """
        elif 'GRAYU' in labels:
            # 1. Get symptoms from the property string
            cypher = "MATCH (d:Disease {id: $id}) RETURN d.symptoms AS symptoms"
            res = self.client.run_query(cypher, {"id": cid})
            symptoms = set()
            if res and res[0]['symptoms']:
                symptoms.update(s.strip() for s in re.split(r'[,;]', res[0]['symptoms']) if s.strip())
            
            # 2. Get Ayurvedic terms from associated formulations
            cypher = """
            MATCH (f:Formulation)-[r:ASSOCIATED_WITH]->(d:Disease {id: $id})
            WHERE r.Ayurvedic_term IS NOT NULL
            RETURN DISTINCT r.Ayurvedic_term AS name
            """
            results = self.client.run_query(cypher, {"id": cid})
            symptoms.update(r['name'] for r in results if r['name'])
            return list(symptoms)
        else:
            return []

        results = self.client.run_query(cypher, {"id": cid})
        return [r['name'] for r in results if r['name']]

    def generate_follow_up(self, top_candidates: list, patient_symptoms: list):
        """
        Analyzes top candidates to find distinguishing symptoms and generates a question.
        """
        if not self.gemini_client:
            return "Could you provide more details about your symptoms?"

        # We take the top 2 candidates
        if len(top_candidates) < 2:
            return None
            
        c1 = top_candidates[0]['candidate']
        c2 = top_candidates[1]['candidate']
        
        s1 = set(self._get_full_symptoms(c1))
        s2 = set(self._get_full_symptoms(c2))
        
        # Symptoms in C1 but not in C2, and not already reported by patient
        patient_symptoms_lower = set(s.lower() for s in patient_symptoms)
        distinguishing_for_c1 = [s for s in s1 if s.lower() not in s2 and s.lower() not in patient_symptoms_lower]
        distinguishing_for_c2 = [s for s in s2 if s.lower() not in s1 and s.lower() not in patient_symptoms_lower]
        
        prompt = f"""
        You are an expert Ayurvedic and Medical diagnostic assistant.
        The patient presentation is ambiguous between two possibilities:
        1. {c1['name']} ({c1['labels'][0]})
        2. {c2['name']} ({c2['labels'][0]})
        
        Current Patient Symptoms: {patient_symptoms}
        
        Potential distinguishing symptoms for {c1['name']}: {distinguishing_for_c1[:5]}
        Potential distinguishing symptoms for {c2['name']}: {distinguishing_for_c2[:5]}
        
        Ask ONE short, professional, and empathetic question to check for a symptoms that would help differentiate between these two. 
        Focus on the most clinically significant difference.
        Do not provide the diagnosis yet. Just ask the question.
        """

        try:
            response = self.gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text.strip()
        except Exception as e:
            print(f"Error generating follow-up: {e}")
            return "Could you tell me more about any other sensations or changes you've noticed?"

if __name__ == "__main__":
    # Test stub
    client = Neo4jClient(os.getenv("NEO4J_URI"), os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
    try:
        interrogator = Interrogator(client)
        # Mock candidates
        mock_cands = [
            {"candidate": {"id": "BS_37796009", "name": "Migraine", "labels": ["Condition", "BODHI_S"]}},
            {"candidate": {"id": "BS_398057008", "name": "Tension Headache", "labels": ["Condition", "BODHI_S"]}}
        ]
        # res = interrogator.generate_follow_up(mock_cands, ["Headache"])
        # print(res)
    finally:
        client.close()
