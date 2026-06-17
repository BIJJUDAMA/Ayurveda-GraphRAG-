import csv
import json
import os
from collections import defaultdict

class AuditEngine:
    def __init__(self, data_dir='Data', docs_dir='docs/audit'):
        self.data_dir = data_dir
        self.docs_dir = docs_dir
        os.makedirs(self.docs_dir, exist_ok=True)

    def audit_grayu(self):
        print("Auditing GRAYU...")
        node_labels = defaultdict(int)
        node_properties = defaultdict(set)
        edge_types = defaultdict(int)
        edge_properties = defaultdict(set)
        
        nodes_path = os.path.join(self.data_dir, 'GRAYU', 'data', 'graph_nodes.csv')
        edges_path = os.path.join(self.data_dir, 'GRAYU', 'data', 'graph_edges.csv')

        with open(nodes_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                labels = row.get('label', '').split(';')
                for label in labels:
                    if label:
                        node_labels[label] += 1
                
                node_properties['id'].add(type(row.get('id')).__name__)
                node_properties['label'].add(type(row.get('label')).__name__)
                node_properties['name'].add(type(row.get('name')).__name__)
                
                attr_str = row.get('attributes', '{}')
                if attr_str:
                    try:
                        attrs = json.loads(attr_str)
                        for k, v in attrs.items():
                            node_properties[k].add(type(v).__name__)
                    except json.JSONDecodeError:
                        pass
                    
        with open(edges_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                rel_type = row.get('relationship', '')
                if rel_type:
                    edge_types[rel_type] += 1
                    
                edge_properties['source'].add(type(row.get('source')).__name__)
                edge_properties['target'].add(type(row.get('target')).__name__)
                edge_properties['relationship'].add(type(row.get('relationship')).__name__)
                
                attr_str = row.get('properties', '{}')
                if attr_str:
                    try:
                        attrs = json.loads(attr_str)
                        for k, v in attrs.items():
                            edge_properties[k].add(type(v).__name__)
                    except json.JSONDecodeError:
                        pass
                    
        output_file = os.path.join(self.docs_dir, 'GRAYU_inventory.md')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# GRAYU Graph Inventory\n\n")
            f.write("## Entity Inventory\n")
            f.write("| Node Label | Count |\n|---|---|\n")
            for k, v in sorted(node_labels.items()):
                f.write(f"| {k} | {v} |\n")
                
            f.write("\n## Relationship Inventory\n")
            f.write("| Relationship Type | Count |\n|---|---|\n")
            for k, v in sorted(edge_types.items()):
                f.write(f"| {k} | {v} |\n")
                
            f.write("\n## Property Inventory\n")
            f.write("### Node Properties\n")
            f.write("| Property Name | Types |\n|---|---|\n")
            for k, v in sorted(node_properties.items()):
                f.write(f"| {k} | {', '.join(v)} |\n")
                
            f.write("\n### Relationship Properties\n")
            f.write("| Property Name | Types |\n|---|---|\n")
            for k, v in sorted(edge_properties.items()):
                f.write(f"| {k} | {', '.join(v)} |\n")
        
        return output_file

    def audit_bodhi(self, name):
        print(f"Auditing {name}...")
        node_labels = defaultdict(int)
        node_properties = defaultdict(set)
        edge_types = defaultdict(int)
        edge_properties = defaultdict(set)
        unique_nodes = defaultdict(set)
        
        path = os.path.join(self.data_dir, name, 'triples.jsonl')

        with open(path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip(): continue
                try:
                    data = json.loads(line)
                    head_type = data.get('head_type')
                    tail_type = data.get('tail_type')
                    h = data.get('head')
                    t = data.get('tail')
                    
                    if head_type and h: unique_nodes[head_type].add(h)
                    if tail_type and t: unique_nodes[tail_type].add(t)
                    if head_type: node_labels[head_type] += 1
                    if tail_type: node_labels[tail_type] += 1
                    
                    rel = data.get('relation')
                    if rel: edge_types[rel] += 1
                    
                    props = data.get('properties', {})
                    if props:
                        for k, v in props.items():
                            edge_properties[k].add(type(v).__name__)
                        
                    node_properties['id'].add('str')
                    node_properties['type'].add('str')
                    edge_properties['head'].add('str')
                    edge_properties['tail'].add('str')
                    edge_properties['relation'].add('str')
                except json.JSONDecodeError:
                    pass
                    
        output_file = os.path.join(self.docs_dir, f'{name}_inventory.md')
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"# {name} Graph Inventory\n\n")
            f.write("## Entity Inventory\n")
            f.write("| Node Label | Unique Count | Occurrences |\n|---|---|---|\n")
            for k in sorted(node_labels.keys()):
                f.write(f"| {k} | {len(unique_nodes[k])} | {node_labels[k]} |\n")
                
            f.write("\n## Relationship Inventory\n")
            f.write("| Relationship Type | Count |\n|---|---|\n")
            for k, v in sorted(edge_types.items()):
                f.write(f"| {k} | {v} |\n")
                
            f.write("\n## Property Inventory\n")
            f.write("### Node Properties\n")
            f.write("| Property Name | Types |\n|---|---|\n")
            for k, v in sorted(node_properties.items()):
                f.write(f"| {k} | {', '.join(v)} |\n")
                
            f.write("\n### Relationship Properties\n")
            f.write("| Property Name | Types |\n|---|---|\n")
            for k, v in sorted(edge_properties.items()):
                f.write(f"| {k} | {', '.join(v)} |\n")
        
        return output_file

    def run_all(self):
        results = []
        results.append(self.audit_grayu())
        results.append(self.audit_bodhi('BODHI-M'))
        results.append(self.audit_bodhi('BODHI-S'))
        print("Audit complete.")
        return results
