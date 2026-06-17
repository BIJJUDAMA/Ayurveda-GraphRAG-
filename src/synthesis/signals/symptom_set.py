import re
from src.utils.neo4j_client import Neo4jClient

class SymptomSimilarity:
    def __init__(self, client: Neo4jClient):
        self.client = client

    def _extract_symptoms(self, entity: dict):
        """Extracts symptom set from entity dict or queries graph if missing."""
        eid = entity.get('id', '')
        labels = entity.get('labels', [])
        
        # If symptoms are already provided in the dict
        if 'symptom_list' in entity:
            return set(s.lower() for s in entity['symptom_list'])
        
        symptoms = set()
        
        # 1. Handle BODHI_S: Symptoms are nodes connected by PRESENT_IN
        if 'BODHI_S' in labels or eid.startswith('BS_'):
            cypher = """
            MATCH (n {id: $id})<-[:PRESENT_IN]-(m:Symptom)
            RETURN m.name as name
            """
            results = self.client.run_query(cypher, {"id": eid})
            symptoms.update(r['name'].lower() for r in results if r['name'])
        
        # 2. Handle GRAYU: Symptoms are in a property string or Ayurvedic terms in associations
        if 'GRAYU' in labels or eid.startswith('GR_'):
            # Check property string first
            if 'symptoms' in entity and entity['symptoms']:
                prop_symptoms = set(s.strip().lower() for s in re.split(r'[,;]', entity['symptoms']) if s.strip())
                symptoms.update(prop_symptoms)
            else:
                # Fallback: Query properties from the graph if not in dict
                cypher = "MATCH (n:GRAYU {id: $id}) RETURN n.symptoms AS symptoms"
                res = self.client.run_query(cypher, {"id": eid})
                if res and res[0]['symptoms']:
                    prop_symptoms = set(s.strip().lower() for s in re.split(r'[,;]', res[0]['symptoms']) if s.strip())
                    symptoms.update(prop_symptoms)
            
            # Also include Ayurvedic terms from associated formulations as "symptoms" (clinical manifestations)
            cypher = """
            MATCH (f:Formulation)-[r:ASSOCIATED_WITH]->(d:Disease {id: $id})
            WHERE r.Ayurvedic_term IS NOT NULL
            RETURN DISTINCT r.Ayurvedic_term AS name
            """
            results = self.client.run_query(cypher, {"id": eid})
            symptoms.update(r['name'].lower() for r in results if r['name'])
            
        return symptoms

    def compute(self, entity_a: dict, entity_b: dict) -> float:
        s_a = self._extract_symptoms(entity_a)
        s_b = self._extract_symptoms(entity_b)
        
        if not s_a or not s_b:
            return 0.0
            
        intersection = s_a.intersection(s_b)
        union = s_a.union(s_b)
        
        return float(len(intersection) / len(union))
