# Codebase Navigation Guide

This document serves as a roadmap for engineers to understand the repository's structure and navigate its modules.

## Directory Structure

```text
C:\My-Files\Internship\grayu\
├───Data\                       # Source datasets (CSV, JSONL)
├───docs\                       # Documentation (Architecture, Schema, Inventories)
├───graph\                      # Neo4j import data and processing scripts
├───logs\                       # Session-specific audit trails (JSON/Markdown)
├───src\                        # Source code
│   ├───audit\                  # Data auditing logic
│   ├───load\                   # Neo4j data ingestion modules
│   ├───pipeline\               # Agentic orchestration, tools, and CLI
│   ├───reasoning\              # Ranking and scoring engines
│   ├───retrieval\              # Domain-specific graph retrievers
│   ├───sidecar\                # GPU-accelerated embedding service (FastAPI)
│   ├───synthesis\              # Cross-graph similarity signals and classification
│   └───utils\                  # Common utilities (Neo4j client, Logger)
├───main.py                     # Primary entry point
└───docker-compose.yml          # Infrastructure orchestration
```

## Module Responsibilities

### 1. The Orchestration Layer (`src/pipeline/`)
*   **`agent.py`**: The `AyurvedicClinicalAgent` class. This is where Gemini AI is initialized with its toolset for agentic reasoning.
*   **`orchestrator.py`**: A deterministic `DiagnosticOrchestrator` for procedural reasoning.
*   **`symptom_processor.py`**: Dedicated module for clinical term extraction.
*   **`clinical_resolver.py`**: Handles natural language symptom extraction and graph validation.
*   **`evidence_explorer.py`**: Performs deep graph traversals to find classical references and therapeutic paths.

### 2. Retrieval & Data Loading (`src/retrieval/` & `src/load/`)
*   **`grayu_retriever.py`**: Optimized for the Ayurvedic domain. It searches disease properties and enriches candidates with clinical terms from formulations.
*   **`bodhi_retriever.py`**: Optimized for the Medical domain. It traverses symptom-to-condition relationships.
*   **`grayu.py` / `bodhi.py`**: Ingestion logic that handles domain-specific ID prefixing and relationship properties.

### 3. The Similarity Engine (`src/synthesis/`)
*   **`similarity_engine.py`**: The `MultiSignalSimilarityEngine` orchestrator.
*   **`signals/`**: Individual implementations for Semantic (E5), Sparse (SPLADE), Structural (Graph), and Clinical (Symptom Set) similarity.
*   **`gemini_classifier.py`**: The final classification layer that uses Gemini to interpret the similarity signals.

### 4. Reasoning & Ranking (`src/reasoning/`)
*   **`ranking_engine.py`**: Implements the 70/30 weighted scoring logic for symptom coverage and cross-graph alignment bonuses.

### 5. Infrastructure & Utilities (`src/utils/` & `src/sidecar/`)
*   **`neo4j_client.py`**: A thread-safe wrapper for Neo4j operations, instrumented for tracing.
*   **`observability.py`**: The `SessionLogger` that manages the structured audit trail.
*   **`sidecar/app.py`**: The FastAPI service that bridges the main app to the GPU for heavy model inference.

## Common Workflows

*   **Adding a new similarity signal**: Create a new class in `src/synthesis/signals/` and register it in `src/synthesis/similarity_engine.py`.
*   **Modifying the Agent's behavior**: Update the system instruction or add a new tool method in `src/pipeline/agent.py`.
*   **Fixing retrieval logic**: Check `grayu_retriever.py` or `bodhi_retriever.py` for Cypher query optimizations.
*   **Updating the Graph Schema**: Modify the loaders in `src/load/` and run `main.py --wipe --load --verify`.
