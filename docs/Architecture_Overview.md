# Architecture Overview: Ayurveda GraphRAG Clinical Orchestrator

This document provides a high-level overview of the system architecture, component interactions, and the diagnostic workflow.

## System Philosophy
The Ayurveda GraphRAG system is designed for **100% evidence-based clinical reasoning**. It avoids heuristic "Dosha" logic, instead relying on structural evidence extracted from classical Ayurvedic texts (GRAYU) and modern medical ontologies (BODHI).

## High-Level Architecture

```mermaid
graph TD
    User((Patient/User))
    --> CLI[Clinical CLI]
    --> Agent[Ayurvedic Clinical Agent]

    subgraph "Clinical Tools (Stacked)"
        Resolver[Clinical Entity Resolver]
        --> Retriever[Diagnostic Evidence Retriever]
        --> Similarity[Similarity Engine]
        --> Interrogator[Interrogator]
        --> Explorer[Evidence Explorer]
    end

    Agent --> Resolver
    Explorer --> Neo4j[(Neo4j Graph Database)]

    subgraph "Knowledge Layers"
        GRAYU[GRAYU Domain]
        --> BODHI[BODHI Domains]
        --> Sidecar[Embedding GPU Sidecar]
    end

    Neo4j --- GRAYU
    Sidecar -.-> Similarity

    subgraph "Observability"
        Logger[Session Logger]
    end

    Agent -.-> Logger
    Neo4j -.-> Logger
```

## Core Components

### 1. Clinical Orchestrator (`AyurvedicClinicalAgent`)
The "brain" of the system, powered by `gemini-2.5-flash`. It uses a suite of 5 tools to navigate the knowledge graphs, resolve terminology mismatches, and synthesize findings into a diagnostic report.

### 2. Knowledge Graph Infrastructure
A unified Neo4j instance containing three distinct domains:
*   **GRAYU**: Ayurvedic classical knowledge (Diseases, Formulations, Plants).
*   **BODHI-M**: Medical concepts and drug interactions.
*   **BODHI-S**: Clinical conditions and symptom manifestations.

### 3. Runtime Similarity Engine
A multi-signal engine that discovers alignments between Ayurvedic and Medical concepts at query time. It eliminates the need for manual ontology mapping by combining semantic, lexical, structural, and clinical signals.

### 4. Embedding GPU Sidecar
A specialized FastAPI service that provides high-performance dense (E5) and sparse (SPLADE) embeddings, offloading heavy computation to the GPU.

### 5. Observability Suite
A high-fidelity tracing system that generates a complete audit trail for every clinical session, ensuring every diagnostic decision can be scrutinized and verified against the source code and graph data.

## Runtime Flow

1.  **Patient Intake**: User enters symptoms via the Clinical CLI.
2.  **Entity Resolution**: The Agent resolves natural language into graph-validated entities (Symptoms/Conditions).
3.  **Evidence Retrieval**: The Agent retrieves candidate diseases from both Ayurvedic and Medical graphs, calculating initial coverage scores.
4.  **Cross-Graph Alignment**: The Agent triggers the Similarity Engine to find overlaps (e.g., aligning *Jwara* with *Fever*).
5.  **Interactive Disambiguation**: If candidates are ambiguous, the Agent asks follow-up questions to narrow the search.
6.  **Evidence Synthesis**: Once a diagnosis is reached, the Agent explores the full evidence chain (Paths to herbs/formulations) and generates a structured report.
