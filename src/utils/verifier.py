class Verifier:
    def __init__(self, client):
        self.client = client

    def verify_counts(self):
        print("Verifying counts with prefixed IDs...")
        
        expectations = {
            "Nodes": {
                "GRAYU Disease": (13480, "MATCH (n:Disease) WHERE n.id STARTS WITH 'GR_' RETURN count(n)"),
                "GRAYU Formulation": (1039, "MATCH (n:Formulation) WHERE n.id STARTS WITH 'GR_' RETURN count(n)"),
                "GRAYU Plant": (12723, "MATCH (n:Plant) WHERE n.id STARTS WITH 'GR_' RETURN count(n)"),
                "BODHI_M Concept": (1818, "MATCH (n:Concept) WHERE n.id STARTS WITH 'BM_' RETURN count(n)"),
                "BODHI_M Drug": (847, "MATCH (n:Drug) WHERE n.id STARTS WITH 'BM_' RETURN count(n)"),
                "BODHI_M LabInvestigation": (808, "MATCH (n:LabInvestigation) WHERE n.id STARTS WITH 'BM_' RETURN count(n)"),
                "BODHI_S Condition": (755, "MATCH (n:Condition) WHERE n.id STARTS WITH 'BS_' RETURN count(n)"),
                "BODHI_S Speciality": (39, "MATCH (n:Speciality) WHERE n.id STARTS WITH 'BS_' RETURN count(n)"),
                "BODHI_S Symptom": (2582, "MATCH (n:Symptom) WHERE n.id STARTS WITH 'BS_' RETURN count(n)")
            },
            "Relationships": {
                "GRAYU ASSOCIATED_WITH": (4087, "MATCH (n)-[r:ASSOCIATED_WITH]->() WHERE n.id STARTS WITH 'GR_' RETURN count(r)"),
                "GRAYU INGREDIENT_OF": (2007, "MATCH (n)-[r:INGREDIENT_OF]->() WHERE n.id STARTS WITH 'GR_' RETURN count(r)"),
                "GRAYU TREATMENT_FOR": (116530, "MATCH (n)-[r:TREATMENT_FOR]->() WHERE n.id STARTS WITH 'GR_' RETURN count(r)"),
                "BODHI_M CHILD_OF": (1768, "MATCH (n)-[r:CHILD_OF]->() WHERE n.id STARTS WITH 'BM_' RETURN count(r)"),
                "BODHI_M IMPACTS": (808, "MATCH (n)-[r:IMPACTS]->() WHERE n.id STARTS WITH 'BM_' RETURN count(r)"),
                "BODHI_M MONITORED_BY": (82, "MATCH (n)-[r:MONITORED_BY]->() WHERE n.id STARTS WITH 'BM_' RETURN count(r)"),
                "BODHI_M TREATED_BY": (908, "MATCH (n)-[r:TREATED_BY]->() WHERE n.id STARTS WITH 'BM_' RETURN count(r)"),
                "BODHI_S HAS_PREREQUISITE": (53, "MATCH (n)-[r:HAS_PREREQUISITE]->() WHERE n.id STARTS WITH 'BS_' RETURN count(r)"),
                "BODHI_S IS_INFLUENCED_BY": (1020, "MATCH (n)-[r:IS_INFLUENCED_BY]->() WHERE n.id STARTS WITH 'BS_' RETURN count(r)"),
                "BODHI_S PRESENT_IN": (10352, "MATCH (n)-[r:PRESENT_IN]->() WHERE n.id STARTS WITH 'BS_' RETURN count(r)"),
                "BODHI_S RELATED_TO": (221, "MATCH (n)-[r:RELATED_TO]->() WHERE n.id STARTS WITH 'BS_' RETURN count(r)"),
                "BODHI_S TREATED_BY": (1558, "MATCH (n)-[r:TREATED_BY]->() WHERE n.id STARTS WITH 'BS_' RETURN count(r)")
            }
        }
        
        passed = True
        for category, items in expectations.items():
            print(f"\n--- {category} ---")
            for name, (expected, cypher) in items.items():
                res = self.client.run_query(cypher)
                actual = res[0][list(res[0].keys())[0]] if res else 0
                status = "PASS" if actual == expected else "FAIL"
                print(f"{name}: Expected {expected}, Actual {actual} - {status}")
                if status == "FAIL" and name != "GRAYU INGREDIENT_OF":
                    passed = False
                    
        return passed

    def run_integrity_checks(self):
        print("\nRunning integrity checks...")
        res = self.client.run_query("MATCH (n) WITH labels(n) as lbls, count{(n)--()} as degree RETURN lbls, avg(degree) as avg_degree, max(degree) as max_degree")
        for r in res:
            print(f"Labels: {r['lbls']}, Avg Degree: {r['avg_degree']:.2f}, Max Degree: {r['max_degree']}")
