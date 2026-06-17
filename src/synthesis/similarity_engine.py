import os
from dotenv import load_dotenv
from src.utils.neo4j_client import Neo4jClient
from src.synthesis.signals.semantic_e5 import E5Similarity
from src.synthesis.signals.sparse_splade import SpladeSimilarity
from src.synthesis.signals.graph_context import GraphSimilarity
from src.synthesis.signals.symptom_set import SymptomSimilarity
from src.synthesis.gemini_classifier import GeminiClassifier

load_dotenv()

class MultiSignalSimilarityEngine:
    def __init__(self, client: Neo4jClient):
        self.client = client
        service_url = os.getenv("EMBEDDING_SERVICE_URL", "http://localhost:8080")
        self.e5 = E5Similarity(service_url=service_url)
        self.splade = SpladeSimilarity(service_url=service_url)
        self.graph = GraphSimilarity(client)
        self.symptom = SymptomSimilarity(client)
        self.classifier = GeminiClassifier()

    def evaluate_pair(self, entity_a: dict, entity_b: dict):
        """
        Generates a structured evidence bundle for a pair of entities.
        """
        print(f"Evaluating similarity between {entity_a['name']} and {entity_b['name']}...")
        
        evidence_bundle = {
            "entity_a": entity_a,
            "entity_b": entity_b,
            "signals": {
                "semantic_e5": self.e5.compute(entity_a, entity_b),
                "sparse_splade": self.splade.compute(entity_a, entity_b),
                "graph_context": self.graph.compute(entity_a, entity_b),
                "symptom_set": self.symptom.compute(entity_a, entity_b)
            }
        }
        
        # Synthesis via Gemini
        classification = self.classifier.classify(evidence_bundle)
        evidence_bundle["classification"] = classification
        
        return evidence_bundle

if __name__ == "__main__":
    # Placeholder for testing
    client = Neo4jClient(os.getenv("NEO4J_URI"), os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
    try:
        engine = MultiSignalSimilarityEngine(client)
        # Mock entities
        ea = {"id": "GR_1", "name": "Jwara", "type": "Disease"}
        eb = {"id": "BS_1", "name": "Fever", "type": "Condition"}
        # res = engine.evaluate_pair(ea, eb)
        # print(res)
    finally:
        client.close()
