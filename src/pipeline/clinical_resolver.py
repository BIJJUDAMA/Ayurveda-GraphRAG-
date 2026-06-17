import os
import json
import re
from google import genai
from google.genai import types
from dotenv import load_dotenv
from src.utils.neo4j_client import Neo4jClient

load_dotenv()

class ClinicalEntityResolver:
    def __init__(self, client: Neo4jClient):
        self.client = client
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            self.gemini = None
        else:
            self.gemini = genai.Client(api_key=api_key)

    def _lookup_graph_vocabulary(self, term: str):
        """Checks if a term or similar term exists in the graph labels/names."""
        cypher = """
        MATCH (n)
        WHERE labels(n) IN [['Symptom', 'BODHI_S'], ['Condition', 'BODHI_S'], ['Disease', 'GRAYU']]
        AND toLower(n.name) CONTAINS toLower($term)
        RETURN n.name AS name, labels(n)[0] AS type
        LIMIT 5
        """
        results = self.client.run_query(cypher, {"term": term})
        return results

    def resolve_entities(self, text: str):
        """
        Extracts and resolves clinical entities from natural language.
        """
        if not self.gemini:
            return [{"term": s.strip(), "resolved": s.strip()} for s in text.split(",") if s.strip()]

        prompt = f"""
        You are a clinical intake assistant. 
        Extract a list of discrete medical symptoms/conditions from the following patient description.
        For each entity, provide:
        1. 'term': The raw term from patient.
        2. 'resolved': A normalized clinical term.
        3. 'synonyms': Potential Ayurvedic or Western synonyms (e.g., 'Aruchi' for 'Loss of Appetite').
        
        Return only a JSON array of objects.
        
        Patient: "{text}"
        """

        try:
            response = self.gemini.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            entities = json.loads(response.text)
            
            # Post-process: Validate against graph
            for ent in entities:
                matches = self._lookup_graph_vocabulary(ent['resolved'])
                if matches:
                    ent['graph_matches'] = matches
                else:
                    # Try synonyms
                    for syn in ent.get('synonyms', []):
                        matches = self._lookup_graph_vocabulary(syn)
                        if matches:
                            ent['graph_matches'] = matches
                            break
            return entities
        except Exception as e:
            print(f"Error in resolution: {e}")
            return [{"term": text, "resolved": text}]

if __name__ == "__main__":
    client = Neo4jClient(os.getenv("NEO4J_URI"), os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
    try:
        resolver = ClinicalEntityResolver(client)
        res = resolver.resolve_entities("I feel very tired and have no appetite, and my head feels heavy.")
        print(json.dumps(res, indent=2))
    finally:
        client.close()
