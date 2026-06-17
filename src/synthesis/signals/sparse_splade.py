import requests

class SpladeSimilarity:
    def __init__(self, service_url='http://localhost:8080'):
        self.service_url = service_url
        print(f"Connecting to SPLADE Sidecar at {service_url}...")

    def _get_sparse_vector(self, text: str):
        response = requests.post(
            f"{self.service_url}/encode/sparse",
            json={"text": text}
        )
        response.raise_for_status()
        data = response.json()
        # Convert to dictionary {index: weight}
        return dict(zip(data["indices"], data["weights"]))

    def _dot_product(self, vec_a: dict, vec_b: dict):
        """Computes dot product of two sparse vectors."""
        score = 0.0
        # Iterate through smaller vector for efficiency
        if len(vec_a) > len(vec_b):
            vec_a, vec_b = vec_b, vec_a
            
        for idx, weight in vec_a.items():
            if idx in vec_b:
                score += weight * vec_b[idx]
        return score

    def compute(self, entity_a: dict, entity_b: dict) -> float:
        try:
            name_a = entity_a.get('name', '')
            name_b = entity_b.get('name', '')
            
            if not name_a or not name_b:
                return 0.0
                
            vec_a = self._get_sparse_vector(name_a)
            vec_b = self._get_sparse_vector(name_b)
            
            # SPLADE scores can be > 1, normalize or cap if necessary
            # For this context, we use the raw dot product as a relative signal
            # but usually it's better to apply some sigmoid or normalization.
            dot = self._dot_product(vec_a, vec_b)
            
            # Simple normalization for the signal (heuristic)
            return float(min(dot / 10.0, 1.0))
        except Exception as e:
            print(f"SPLADE sidecar error: {e}")
            return 0.0
