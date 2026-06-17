# Deployment & Clinical Observability

This document outlines the infrastructure setup and the high-fidelity tracing system used to monitor and audit clinical sessions.

## 1. Deployment Architecture

The system uses a containerized infrastructure for its heavy-duty components, while the core orchestrator runs in the host environment to allow for rapid development and direct CLI interaction.

### Docker Services (`docker-compose.yml`)

*   **`ayurved-neo04j`**:
    *   **Image**: `neo4j:5.12.0`
    *   **Config**: Includes `apoc` plugins, import enabled, and unique constraints for all domains.
    *   **Auth**: `neo4j/1234`.
*   **`clinical-embedding-sidecar`**:
    *   **Image**: `pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime`
    *   **Purpose**: Provides a GPU-accelerated FastAPI endpoint for E5 and SPLADE embeddings.
    *   **GPU Access**: Required for low-latency clinical reasoning.

### Connectivity
The main application communicates with the Neo4j instance via `bolt://localhost:7687` and the embedding sidecar via `http://localhost:8080`.

---

## 2. Clinical Observability System

For research-grade clinical systems, transparency is mandatory. The project implements a structured audit trail that captures every step of the diagnostic process.

### Session Logs
Every run of the `AyurvedicClinicalAgent` generates a new directory in `logs/session_YYYY_MM_DD_HHMMSS/`.

#### Log Artifacts:
1.  **`conversation.md`**: A human-readable history of the interaction between the patient and the orchestrator.
2.  **`tool_calls.json`**: Captures every input and output for the 5 clinical tools (Resolution, Retrieval, Similarity, Clarification, Exploration).
3.  **`graph_queries.json`**: Every Cypher query executed against Neo4j, including parameters and result counts.
4.  **`retrieved_context.json`**: The raw data extracted from the graphs that informed the Agent's reasoning.
5.  **`decisions.json`**: Technical rationales for ranking candidates and choosing follow-up questions.
6.  **`final_response.md`**: The exact diagnostic report delivered to the user.
7.  **`metadata.json`**: Model version (`gemini-2.5-flash`), session duration, and token consumption metrics.

### Instrumentation Strategy
Observability is baked into the core classes:
*   **`SessionLogger`**: Centralized manager for the log directory and file writes.
*   **`Neo4jClient`**: Reports all executed queries to the active logger.
*   **`AyurvedicClinicalAgent`**: Logs tool calls and final synthesis.
*   **`RankingEngine`**: Records alignment bonuses and top candidate selections as "decisions".

---

## 3. Operations & Maintenance

### Starting the Infrastructure
```bash
docker-compose up -d
```

### Initial Data Load
```bash
python main.py --load --verify
```

### Monitoring GPU Usage
To verify the sidecar is utilizing the GPU for embeddings:
```bash
nvidia-smi
```

### Reviewing Session Traces
After a clinical session, navigate to the latest folder in `logs/` to review the decision chain and graph evidence retrieved by the agent.
