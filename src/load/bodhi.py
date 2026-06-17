import json
import os
import re

class BodhiLoader:
    def __init__(self, client):
        self.client = client
        self.data_dir = "Data"

    def _extract_names(self, nl_text, head_type, tail_type):
        pattern = r"(.+?) \((.+?)\)"
        matches = re.findall(pattern, nl_text)
        
        if len(matches) >= 2:
            head_name = matches[0][0].strip()
            tail_name = matches[1][0].strip()
            return head_name, tail_name
        return None, None

    def load_domain(self, subfolder, domain_label, prefix):
        print(f"Loading {domain_label} with '{prefix}' prefix from {subfolder}...")
        
        triples_path = os.path.join(self.data_dir, subfolder, "triples.jsonl")
        nl_facts_path = os.path.join(self.data_dir, subfolder, "nl_facts.jsonl")

        if not os.path.exists(triples_path) or not os.path.exists(nl_facts_path):
            print(f"Error: Missing files in {subfolder}")
            return

        self.client.query(f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{domain_label}) REQUIRE n.id IS UNIQUE")

        print("Processing triples and names...")
        with open(triples_path, 'r', encoding='utf-8') as tf, \
             open(nl_facts_path, 'r', encoding='utf-8') as nlf:
            
            batch = []
            batch_size = 500
            
            for t_line, n_line in zip(tf, nlf):
                try:
                    triple = json.loads(t_line)
                    nl_fact = json.loads(n_line)["text"]
                    
                    h_name, t_name = self._extract_names(nl_fact, triple['head_type'], triple['tail_type'])
                    
                    if h_name and t_name:
                        batch.append({
                            "head_id": prefix + triple['head'],
                            "head_type": triple['head_type'],
                            "head_name": h_name,
                            "tail_id": prefix + triple['tail'],
                            "tail_type": triple['tail_type'],
                            "tail_name": t_name,
                            "relation": triple['relation'],
                            "properties": triple.get('properties', {})
                        })
                    
                    if len(batch) >= batch_size:
                        self._flush_batch(batch, domain_label)
                        batch = []
                except Exception as e:
                    print(f"Error processing line: {e}")

            if batch:
                self._flush_batch(batch, domain_label)

        print(f"{domain_label} loading complete.")

    def _flush_batch(self, batch, domain_label):
        cypher = f"""
        UNWIND $batch AS item
        MERGE (h:{domain_label} {{id: item.head_id}})
        SET h.name = item.head_name
        WITH h, item
        CALL apoc.create.addLabels(h, [item.head_type]) YIELD node AS head
        
        MERGE (t:{domain_label} {{id: item.tail_id}})
        SET t.name = item.tail_name
        WITH head, t, item
        CALL apoc.create.addLabels(t, [item.tail_type]) YIELD node AS tail
        
        WITH head, tail, item
        CALL apoc.merge.relationship(head, item.relation, {{}}, item.properties, tail) YIELD rel
        RETURN count(*)
        """
        self.client.query(cypher, {"batch": batch})

    def load_all(self):
        # Corrected paths relative to Data/
        self.load_domain("BODHI-M", "BODHI_M", "BM_")
        self.load_domain("BODHI-S", "BODHI_S", "BS_")
