from src.utils.neo4j_client import Neo4jClient

class GraphSimilarity:
    def __init__(self, client: Neo4jClient):
        self.client = client

    def _get_neighbors(self, entity_id: str):
        """Retrieves 1-hop and 2-hop neighbors for an entity."""
        # Query for 1-hop and 2-hop neighbors
        cypher = """
        MATCH (n {id: $id})-[r*1..2]-(m)
        RETURN DISTINCT m.name as name
        """
        results = self.client.run_query(cypher, {"id": entity_id})
        return set(r['name'].lower() for r in results if r['name'])

    def compute(self, entity_a: dict, entity_b: dict) -> float:
        id_a = entity_a.get('id')
        id_b = entity_b.get('id')
        
        if not id_a or not id_b:
            return 0.0
            
        neighbors_a = self._get_neighbors(id_a)
        neighbors_b = self._get_neighbors(id_b)
        
        if not neighbors_a or not neighbors_b:
            return 0.0
            
        intersection = neighbors_a.intersection(neighbors_b)
        union = neighbors_a.union(neighbors_b)
        
        return float(len(intersection) / len(union))
