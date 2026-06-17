import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class GeminiClassifier:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Warning: GEMINI_API_KEY not found in environment.")
            self.client = None
        else:
            self.client = genai.Client(api_key=api_key)

    def classify(self, evidence_bundle: dict):
        """
        Takes an evidence bundle and asks Gemini to classify the relationship.
        """
        if not self.client:
            return {
                "match_type": "Classification Unavailable",
                "explanation": "Gemini API key missing."
            }

        entity_a = evidence_bundle['entity_a']
        entity_b = evidence_bundle['entity_b']
        signals = evidence_bundle['signals']

        prompt = f"""
        You are a clinical ontology alignment expert.
        Analyze the following evidence bundle comparing an Ayurvedic entity (GRAYU) and a Medical entity (BODHI).
        
        Entity A (GRAYU): {json.dumps(entity_a, indent=2)}
        Entity B (BODHI): {json.dumps(entity_b, indent=2)}
        
        Evidence Signals:
        - Semantic Similarity (E5): {signals['semantic_e5']:.2f}
        - Sparse Lexical Expansion (SPLADE proxy): {signals['sparse_splade']:.2f}
        - Graph Context Overlap: {signals['graph_context']:.2f}
        - Symptom Set Similarity: {signals['symptom_set']:.2f}
        
        Based on these signals and your clinical knowledge, classify the relationship as one of:
        1. Exact Match
        2. Close Match
        3. Broader Match
        4. Narrower Match
        5. Related Concept
        6. Unrelated
        
        Provide your response as a JSON object with keys 'match_type' and 'explanation'.
        """

        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            return {
                "match_type": "Error",
                "explanation": str(e)
            }

if __name__ == "__main__":
    # Test stub
    classifier = GeminiClassifier()
    bundle = {
        "entity_a": {"name": "Jwara"},
        "entity_b": {"name": "Fever"},
        "signals": {
            "semantic_e5": 0.9,
            "sparse_splade": 0.8,
            "graph_context": 0.7,
            "symptom_set": 0.85
        }
    }
    # print(classifier.classify(bundle))
