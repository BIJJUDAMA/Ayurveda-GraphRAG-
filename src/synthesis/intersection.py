class GraphIntersection:
    @staticmethod
    def intersect(grayu_candidates: list[dict], bodhi_candidates: list[dict]) -> dict:
        """
        Compares GRAYU and BODHI candidate lists based on name similarity.
        Returns a dictionary with overlap and unique candidates.
        """
        # Create lowercased sets for easier matching
        grayu_names = {c['name'].lower(): c for c in grayu_candidates if 'name' in c and c['name']}
        bodhi_names = {c['name'].lower(): c for c in bodhi_candidates if 'name' in c and c['name']}

        overlap = []
        only_grayu = []
        only_bodhi = []

        # Find overlaps and unique GRAYU
        for g_name, g_candidate in grayu_names.items():
            matched = False
            # Check for exact or substring match in BODHI
            for b_name, b_candidate in bodhi_names.items():
                if g_name in b_name or b_name in g_name:
                    overlap.append({
                        "grayu_candidate": g_candidate,
                        "bodhi_candidate": b_candidate,
                        "matched_on": (g_name, b_name)
                    })
                    matched = True
                    break
            
            if not matched:
                only_grayu.append(g_candidate)

        # Find unique BODHI
        for b_name, b_candidate in bodhi_names.items():
            matched = False
            for g_name in grayu_names.keys():
                if b_name in g_name or g_name in b_name:
                    matched = True
                    break
            
            if not matched:
                only_bodhi.append(b_candidate)

        return {
            "overlap": overlap,
            "only_grayu": only_grayu,
            "only_bodhi": only_bodhi
        }

if __name__ == "__main__":
    # Simple test
    g_cands = [{"id": "1", "name": "Typhoid Fever"}, {"id": "2", "name": "Common Cold"}]
    b_cands = [{"id": "3", "name": "Typhoid fever"}, {"id": "4", "name": "Malaria"}]
    
    res = GraphIntersection.intersect(g_cands, b_cands)
    import pprint
    pprint.pprint(res)
