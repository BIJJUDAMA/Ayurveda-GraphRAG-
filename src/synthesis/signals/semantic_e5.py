import requests
import numpy as np
from scipy.spatial.distance import cosine

class E5Similarity:
    def __init__(self, service_url='http://localhost:8080'):
        self.service_url = service_url
        print(f"Connecting to E5 Sidecar at {service_url}...")

    def _get_embedding(self, text: str):
        response = requests.post(
            f"{self.service_url}/encode/dense",
            json={"text": text}
        )
        response.raise_for_status()
        return np.array(response.json()["embedding"])

    def _get_entity_text(self, entity: dict):
        """Constructs a document string for the entity."""
        name = entity.get('name', '')
        etype = entity.get('type', '')
        symptoms = entity.get('symptoms', '')
        
        text = f"Name: {name}; Type: {etype}; Symptoms: {symptoms}"
        return text

    def compute(self, entity_a: dict, entity_b: dict) -> float:
        try:
            text_a = self._get_entity_text(entity_a)
            text_b = self._get_entity_text(entity_b)
            
            embedding_a = self._get_embedding(text_a)
            embedding_b = self._get_embedding(text_b)
            
            # Cosine similarity = 1 - cosine distance
            sim = 1 - cosine(embedding_a, embedding_b)
            return float(sim)
        except Exception as e:
            print(f"E5 sidecar error: {e}")
            return 0.0
