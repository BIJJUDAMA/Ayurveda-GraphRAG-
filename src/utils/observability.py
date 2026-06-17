import os
import json
from datetime import datetime
from pathlib import Path

class SessionLogger:
    def __init__(self, base_log_dir="logs"):
        self.timestamp = datetime.now().strftime("%Y_%m_%d_%H%M%S")
        self.session_dir = Path(base_log_dir) / f"session_{self.timestamp}"
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize internal state
        self.tool_calls = []
        self.graph_queries = []
        self.decisions = []
        self.context = {}
        
        # Initial file creation
        self._save_json("tool_calls.json", self.tool_calls)
        self._save_json("graph_queries.json", self.graph_queries)
        self._save_json("decisions.json", self.decisions)
        self._save_json("retrieved_context.json", self.context)

    def log_tool_call(self, tool_name, input_data, output_data):
        self.tool_calls.append({
            "tool": tool_name,
            "input": input_data,
            "output": output_data,
            "timestamp": datetime.now().isoformat()
        })
        self._save_json("tool_calls.json", self.tool_calls)

    def log_graph_query(self, query, results_count, params=None):
        self.graph_queries.append({
            "query": query,
            "params": params,
            "results_count": results_count,
            "timestamp": datetime.now().isoformat()
        })
        self._save_json("graph_queries.json", self.graph_queries)

    def log_decision(self, decision_text, evidence=None, reason=None):
        self.decisions.append({
            "decision": decision_text,
            "evidence": evidence,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        })
        self._save_json("decisions.json", self.decisions)

    def update_context(self, key, value):
        self.context[key] = value
        self._save_json("retrieved_context.json", self.context)

    def write_markdown(self, filename, content, mode="a"):
        with open(self.session_dir / filename, mode, encoding="utf-8") as f:
            f.write(content)

    def log_metadata(self, metadata):
        # Merge or overwrite metadata
        existing_metadata = {}
        meta_path = self.session_dir / "metadata.json"
        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                existing_metadata = json.load(f)
        
        existing_metadata.update(metadata)
        self._save_json("metadata.json", existing_metadata)

    def _save_json(self, filename, data):
        with open(self.session_dir / filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
