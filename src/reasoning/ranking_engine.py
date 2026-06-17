class RankingEngine:
    def __init__(self, logger=None):
        self.logger = logger
        # Refined weights focusing on evidence coverage and alignment
        self.weights = {
            "coverage": 0.7,      # Importance of symptom match quality
            "alignment": 0.3      # Bonus for candidates appearing in both graphs
        }

    def score_candidate(self, candidate: dict):
        """
        Scores a single candidate from either GRAYU or BODHI based on evidence coverage.
        """
        coverage = candidate.get('coverage_score', 0)
        final_score = (coverage * self.weights['coverage'])
        
        return {
            "candidate": candidate,
            "coverage_component": round(coverage * self.weights['coverage'], 2),
            "final_score": round(final_score, 2)
        }

    def rank_results(self, grayu_results: list, bodhi_results: list):
        """
        Ranks all candidates and incorporates cross-graph alignment bonuses.
        """
        scored_results = []
        
        # 1. Score all candidates independently
        for res in grayu_results + bodhi_results:
            scored_results.append(self.score_candidate(res))
            
        # 2. Add Alignment Bonus
        # If the same name (fuzzy) appears in both sets, we boost it.
        for item in scored_results:
            name = item['candidate']['name'].lower()
            other_domain = 'BODHI_S' if 'GRAYU' in item['candidate']['labels'] else 'GRAYU'
            match_found = any(name in other['name'].lower() or other['name'].lower() in name 
                             for other in (grayu_results + bodhi_results) 
                             if other_domain in other['labels'])
            
            if match_found:
                item['alignment_bonus'] = self.weights['alignment']
                item['final_score'] += self.weights['alignment']
                if self.logger:
                    self.logger.log_decision(
                        f"Applied alignment bonus to {item['candidate']['name']}",
                        evidence={"other_domain": other_domain},
                        reason="Cross-graph lexical overlap found"
                    )
            else:
                item['alignment_bonus'] = 0.0

        # Sort by final score descending
        results = sorted(scored_results, key=lambda x: x['final_score'], reverse=True)
        
        # 3. Add Confidence Gate Metadata
        summary = {
            "top_candidate": results[0]['candidate']['name'] if results else None,
            "top_score": results[0]['final_score'] if results else 0,
            "confidence_level": "LOW",
            "count": len(results)
        }
        
        if results:
            score = results[0]['final_score']
            if score >= 0.6:
                summary["confidence_level"] = "HIGH"
            elif score >= 0.3:
                summary["confidence_level"] = "MEDIUM"
            else:
                summary["confidence_level"] = "LOW (Insufficient Evidence)"

        final_output = {
            "summary": summary,
            "candidates": results
        }
        
        if self.logger and results:
            self.logger.log_decision(
                f"Top candidate selected: {results[0]['candidate']['name']}",
                evidence={"score": results[0]['final_score'], "confidence": summary["confidence_level"]}
            )
            
        return final_output

if __name__ == "__main__":
    engine = RankingEngine()
    
    # Mock data
    grayu_res = [{
        "id": "GR_1", "name": "Amlapitta", "labels": ["Disease", "GRAYU"],
        "coverage_score": 0.8
    }]
    bodhi_res = [{
        "id": "BS_1", "name": "Gastritis", "labels": ["Condition", "BODHI_S"],
        "coverage_score": 0.7
    }]
    
    ranked = engine.rank_results(grayu_res, bodhi_res)
    for r in ranked:
        print(f"Candidate: {r['candidate']['name']} | Score: {r['final_score']} (Bonus: {r['alignment_bonus']})")
