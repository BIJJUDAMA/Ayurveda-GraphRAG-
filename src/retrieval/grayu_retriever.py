import os
from src.utils.neo4j_client import Neo4jClient

class GrayuRetriever:
    def __init__(self, client: Neo4jClient):
        self.client = client

    def retrieve_by_symptoms(self, symptoms: list[str], limit: int = 10):
        print(f"Retrieving candidate diseases from GRAYU for symptoms: {symptoms}")
    
        # GRAYU refinement: 
        # 1. Match disease names OR symptom property containing keywords.
        # 2. Enrich with Ayurvedic terms from associated formulations.
        # 3. Incorporate direct Plant -> Disease (TREATMENT_FOR) links.
        # 4. Use 'no_of_symptoms' property for coverage denominator.
    
        # Build flexible match condition for both name and symptoms property
        match_conditions = []
        for s in symptoms:
            s_low = s.lower()
            match_conditions.append(f"toLower(d.name) CONTAINS '{s_low}'")
            match_conditions.append(f"toLower(d.symptoms) CONTAINS '{s_low}'")
    
        conditions_str = " OR ".join(match_conditions)
        if not conditions_str:
            return []
    
        cypher = f"""
        MATCH (d:Disease)
        WHERE {conditions_str}
    
        // Enrich with Ayurvedic clinical terms from formulations
        OPTIONAL MATCH (f:Formulation)-[r:ASSOCIATED_WITH]->(d)
        WITH d, collect(DISTINCT r.Ayurvedic_term) AS ayurvedic_symptoms
    
        // Also check if any plants specifically treat this (TREATMENT_FOR)
        OPTIONAL MATCH (p:Plant)-[:TREATMENT_FOR]->(d)
        WITH d, ayurvedic_symptoms, count(DISTINCT p) AS treating_plants
    
        // Basic matched count based on query matches
        // (In a production system, we'd count which symptoms specifically matched)
        WITH d, ayurvedic_symptoms, treating_plants, 1 AS matched_count 
    
        RETURN 
            d.id AS id, 
            d.name AS name, 
            labels(d) AS labels, 
            matched_count, 
            d.no_of_symptoms AS total_count,
            ayurvedic_symptoms,
            treating_plants,
            CASE WHEN d.no_of_symptoms > 0 THEN (matched_count * 1.0 / d.no_of_symptoms) ELSE 0 END AS coverage_score
        ORDER BY coverage_score DESC, matched_count DESC
        LIMIT $limit
        """
    
        results = self.client.run_query(cypher, {"limit": limit})
        return results

if __name__ == "__main__":
    neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    neo4j_user = os.getenv("NEO4J_USER", "neo4j")
    neo4j_password = os.getenv("NEO4J_PASSWORD", "1234")
    
    client = Neo4jClient(neo4j_uri, neo4j_user, neo4j_password)
    try:
        retriever = GrayuRetriever(client)
        res = retriever.retrieve_by_symptoms(["Fever", "Headache"])
        for r in res:
            print(f"Disease: {r['name']} | Coverage: {r['coverage_score']:.2f} | Ayurvedic Context: {r['ayurvedic_symptoms']}")
    finally:
        client.close()
