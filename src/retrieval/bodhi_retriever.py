import os
from src.utils.neo4j_client import Neo4jClient

class BodhiRetriever:
    def __init__(self, client: Neo4jClient):
        self.client = client

    def retrieve_by_symptoms(self, symptoms: list[str], limit: int = 10):
        print(f"Retrieving candidate conditions from BODHI-S for symptoms: {symptoms}")
        
        # We search for BODHI-S Symptom nodes that match the input symptoms,
        # and then traverse to the Conditions they are PRESENT_IN.
        # We also calculate a coverage score: matched_symptoms / total_symptoms_for_condition.
        
        conditions_str = " OR ".join([f"toLower(s.name) CONTAINS '{s_str.lower()}'" for s_str in symptoms])
        if not conditions_str:
            return []
            
        cypher = f"""
        MATCH (s:Symptom)-[:PRESENT_IN]->(c:Condition)
        WHERE {conditions_str}
        WITH c, count(DISTINCT s) AS matched_count, collect(DISTINCT s.name) AS matched_names
        
        // Get total symptoms for this condition to calculate coverage
        OPTIONAL MATCH (all_s:Symptom)-[:PRESENT_IN]->(c)
        WITH c, matched_count, matched_names, count(DISTINCT all_s) AS total_count
        
        RETURN 
            c.id AS id, 
            c.name AS name, 
            labels(c) AS labels, 
            matched_count, 
            total_count,
            matched_names,
            CASE WHEN total_count > 0 THEN (matched_count * 1.0 / total_count) ELSE 0 END AS coverage_score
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
        retriever = BodhiRetriever(client)
        res = retriever.retrieve_by_symptoms(["Fever", "Headache"])
        for r in res:
            print(f"Condition: {r['name']} | Coverage: {r['coverage_score']:.2f} ({r['matched_count']}/{r['total_count']})")
    finally:
        client.close()
