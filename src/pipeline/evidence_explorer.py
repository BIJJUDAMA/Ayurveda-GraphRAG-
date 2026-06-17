from src.utils.neo4j_client import Neo4jClient

class EvidenceExplorer:
    def __init__(self, client: Neo4jClient):
        self.client = client

    def get_evidence_chain(self, disease_id: str):
        """
        Retrieves deep graph evidence for a disease, including formulations and plants.
        """
        # 1. Get Disease Properties
        disease_query = "MATCH (d:Disease {id: $id}) RETURN d"
        disease_info = self.client.run_query(disease_query, {"id": disease_id})
        
        # 2. Get Formulations and Ingredients
        # Path: Disease <-[ASSOCIATED_WITH]- Formulation -[INGREDIENT_OF]-> Plant
        path_query = """
        MATCH (d:Disease {id: $id})
        OPTIONAL MATCH (f:Formulation)-[r:ASSOCIATED_WITH]->(d)
        OPTIONAL MATCH (f)-[i:INGREDIENT_OF]->(p:Plant)
        RETURN 
            f.name AS formulation, 
            r.Ayurvedic_term AS clinical_context,
            collect({herb: p.name, part: i.part_used}) AS ingredients
        """
        path_evidence = self.client.run_query(path_query, {"id": disease_id})
        
        # 3. Get Direct Plant Treatments (TREATMENT_FOR)
        # Path: Plant -[TREATMENT_FOR]-> Disease
        direct_treatment_query = """
        MATCH (p:Plant)-[r:TREATMENT_FOR]->(d:Disease {id: $id})
        RETURN p.name AS plant, r.Source_db AS source, r.pharmacopoeia_ref AS reference
        """
        direct_treatments = self.client.run_query(direct_treatment_query, {"id": disease_id})
        
        # 4. Get BODHI-S Context if applicable
        # (If it's a BODHI ID, we look for symptoms)
        bodhi_query = """
        MATCH (c:Condition {id: $id})
        OPTIONAL MATCH (s:Symptom)-[:PRESENT_IN]->(c)
        RETURN collect(s.name) AS symptoms
        """
        bodhi_evidence = self.client.run_query(bodhi_query, {"id": disease_id})

        return {
            "disease_info": disease_info[0]['d'] if disease_info else {},
            "ayurvedic_evidence": {
                "formulations": path_evidence,
                "direct_plant_treatments": direct_treatments
            },
            "medical_evidence": bodhi_evidence[0]['symptoms'] if bodhi_evidence else []
        }

if __name__ == "__main__":
    import os
    client = Neo4jClient(os.getenv("NEO4J_URI"), os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))
    try:
        explorer = EvidenceExplorer(client)
        # Asthma (GR_1412)
        res = explorer.get_evidence_chain("GR_1412")
        import json
        print(json.dumps(res, indent=2))
    finally:
        client.close()
