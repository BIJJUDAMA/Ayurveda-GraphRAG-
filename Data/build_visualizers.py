import json
import csv
import math

def assign_circular_layout(nodes):
    count = len(nodes)
    if count == 0:
        return
    radius = max(10, count * 0.5)
    angle_step = 2 * math.pi / count
    
    for i, (n_id, node) in enumerate(nodes.items()):
        node["x"] = radius * math.cos(i * angle_step)
        node["y"] = radius * math.sin(i * angle_step)
        if "color" not in node:
            node["color"] = "#007BFF" # Default blue

def parse_jsonl_triples(filepath, prefix=""):
    nodes = {}
    edges = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            data = json.loads(line)
            h_id = prefix + data.get("head", "")
            t_id = prefix + data.get("tail", "")
            
            if h_id not in nodes:
                nodes[h_id] = {"id": h_id, "label": f"{data.get('head', '')} ({data.get('head_type', '')})", "size": 5}
            if t_id not in nodes:
                nodes[t_id] = {"id": t_id, "label": f"{data.get('tail', '')} ({data.get('tail_type', '')})", "size": 5}
                
            edges.append({
                "source": h_id,
                "target": t_id,
                "label": data.get("relation", "")
            })
    return nodes, edges

def parse_csv_graph(nodes_csv, edges_csv, prefix=""):
    nodes = {}
    edges = []
    
    with open(nodes_csv, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            n_id = prefix + row["id"]
            nodes[n_id] = {"id": n_id, "label": row["name"], "size": 5}
            
    with open(edges_csv, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            s_id = prefix + row["source"]
            t_id = prefix + row["target"]
            if s_id not in nodes:
                nodes[s_id] = {"id": s_id, "label": row["source"], "size": 5}
            if t_id not in nodes:
                nodes[t_id] = {"id": t_id, "label": row["target"], "size": 5}
            edges.append({
                "source": s_id,
                "target": t_id,
                "label": row["relationship"]
            })
    return nodes, edges

def generate_html(title, nodes, edges):
    nodes_json = json.dumps(list(nodes.values()))
    edges_json = json.dumps(edges)
    
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <link rel="stylesheet" href="./lib/tom-select/tom-select.css">
    <style>
        body, html {{ margin: 0; padding: 0; width: 100%; height: 100%; font-family: sans-serif; }}
        #sigma-container {{ width: 100%; height: 100vh; }}
        #controls {{ position: absolute; top: 10px; left: 10px; width: 300px; z-index: 10; background: white; padding: 10px; border-radius: 5px; box-shadow: 0 2px 5px rgba(0,0,0,0.2); }}
    </style>
</head>
<body>
    <div id="controls">
        <select id="node-search" placeholder="Search for a node..."></select>
    </div>
    <div id="sigma-container"></div>
    <script src="./lib/sigma/graphology.min.js"></script>
    <script src="./lib/sigma/sigma.min.js"></script>
    <script src="./lib/tom-select/tom-select.complete.min.js"></script>
    <script>
        const nodesData = {nodes_json};
        const edgesData = {edges_json};
        
        const graph = new graphology.Graph();
        nodesData.forEach(n => graph.addNode(n.id, n));
        edgesData.forEach((e, idx) => graph.addEdgeWithKey("e" + idx, e.source, e.target, e));
        
        const container = document.getElementById("sigma-container");
        const renderer = new Sigma(graph, container);
        
        // Tom Select
        const searchSelect = new TomSelect("#node-search", {{
            options: nodesData.map(n => ({{value: n.id, text: n.label}})),
            valueField: 'value',
            labelField: 'text',
            searchField: 'text',
            onChange: function(value) {{
                if (value) {{
                    const nodePosition = renderer.getNodeDisplayData(value);
                    renderer.getCamera().animate({{x: nodePosition.x, y: nodePosition.y, ratio: 0.1}}, {{duration: 500}});
                }}
            }}
        }});
    </script>
</body>
</html>
"""

import os

def main():
    print("Generating BODHI-M visualizer...")
    nodes_bm, edges_bm = parse_jsonl_triples("BODHI-M/triples.jsonl")
    for n in nodes_bm.values(): n["color"] = "#E74C3C"
    assign_circular_layout(nodes_bm)
    with open("visualizer_bodhi_m.html", "w", encoding="utf-8") as f:
        f.write(generate_html("BODHI-M Visualizer", nodes_bm, edges_bm))

    print("Generating BODHI-S visualizer...")
    nodes_bs, edges_bs = parse_jsonl_triples("BODHI-S/triples.jsonl")
    for n in nodes_bs.values(): n["color"] = "#2ECC71"
    assign_circular_layout(nodes_bs)
    with open("visualizer_bodhi_s.html", "w", encoding="utf-8") as f:
        f.write(generate_html("BODHI-S Visualizer", nodes_bs, edges_bs))

    print("Generating GRAYU visualizer...")
    nodes_gr, edges_gr = parse_csv_graph("GRAYU/data/graph_nodes.csv", "GRAYU/data/graph_edges.csv")
    for n in nodes_gr.values(): n["color"] = "#F1C40F"
    assign_circular_layout(nodes_gr)
    with open("visualizer_grayu.html", "w", encoding="utf-8") as f:
        f.write(generate_html("GRAYU Visualizer", nodes_gr, edges_gr))

    print("Generating Combined visualizer...")
    c_nodes_bm, c_edges_bm = parse_jsonl_triples("BODHI-M/triples.jsonl", prefix="BM_")
    c_nodes_bs, c_edges_bs = parse_jsonl_triples("BODHI-S/triples.jsonl", prefix="BS_")
    c_nodes_gr, c_edges_gr = parse_csv_graph("GRAYU/data/graph_nodes.csv", "GRAYU/data/graph_edges.csv", prefix="GR_")
    
    for n in c_nodes_bm.values(): n["color"] = "#E74C3C"
    for n in c_nodes_bs.values(): n["color"] = "#2ECC71"
    for n in c_nodes_gr.values(): n["color"] = "#F1C40F"
    
    combined_nodes = {**c_nodes_bm, **c_nodes_bs, **c_nodes_gr}
    combined_edges = c_edges_bm + c_edges_bs + c_edges_gr
    assign_circular_layout(combined_nodes)
    
    with open("visualizer_combined.html", "w", encoding="utf-8") as f:
        f.write(generate_html("Combined Visualizer", combined_nodes, combined_edges))
        
    print("Done!")

if __name__ == "__main__":
    if os.path.exists("BODHI-M/triples.jsonl") and os.path.exists("GRAYU/data/graph_nodes.csv"):
        main()
