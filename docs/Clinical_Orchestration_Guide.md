# Clinical Orchestration: Gemini-Agentic Workflow

The `AyurvedicClinicalAgent` acts as the primary orchestrator of the clinical reasoning process. It leverages the agentic tool-calling capabilities of `gemini-2.5-flash` to bridge the gap between natural language patient descriptions and structured knowledge graph data.

## The Orchestration Loop

Unlike a static pipeline, the agent makes dynamic decisions based on tool outputs. If a candidate disease has low coverage, it may proactively use the `get_diagnostic_clarification` tool before reaching a conclusion.

## Clinical Tools

The agent has access to five specialized tools, each encapsulating complex logic:

### 1. Clinical Entity Resolver (`resolve_clinical_entities`)
*   **Purpose**: Extracts medical terms from raw text and validates them against the graph's vocabulary.
*   **Implementation**: `src/pipeline/clinical_resolver.py`.
*   **Logic**: Uses Gemini to extract normalized terms and synonyms (e.g., "heavy head" ↔ *Shirogaurava*), then performs a Neo4j fuzzy lookup for graph-existent nodes.

### 2. Diagnostic Evidence Retriever (`retrieve_diagnostic_evidence`)
*   **Purpose**: Finds candidate diseases/conditions in both GRAYU and BODHI.
*   **Implementation**: `src/retrieval/grayu_retriever.py` and `src/retrieval/bodhi_retriever.py`.
*   **Metrics**: Returns a **Coverage Score** based on how many of the patient's symptoms match the disease's known manifestations.

### 3. Graph Similarity & Synthesis Tool (`intersect_graphs_and_align`)
*   **Purpose**: Discovers cross-graph semantic alignments at runtime.
*   **Implementation**: `src/synthesis/similarity_engine.py`.
*   **Detail**: Evaluates candidate pairs (e.g., GRAYU Disease + BODHI Condition) using four independent signals to justify alignment.

### 4. Diagnostic Clarification Tool (`get_diagnostic_clarification`)
*   **Purpose**: Identifies the most useful follow-up question.
*   **Implementation**: `src/pipeline/interrogator.py`.
*   **Logic**: Analyzes the top two candidates, finds distinguishing symptoms present in one but not the other, and asks the patient to confirm or deny them.

### 5. Evidence & Reference Explorer (`explore_evidence_chain`)
*   **Purpose**: Deep-dives into the graph for therapeutic paths.
*   **Implementation**: `src/pipeline/evidence_explorer.py`.
*   **Paths**:
    *   `Disease <-[ASSOCIATED_WITH]- Formulation -[INGREDIENT_OF]-> Plant`
    *   `Plant -[TREATMENT_FOR]-> Disease`

## Interaction Pattern

```mermaid
sequenceDiagram
    participant P as Patient
    participant A as Agent (Gemini)
    participant T as Clinical Tools
    participant G as Knowledge Graphs

    P->>A: "I have a sharp stomach pain..."
    A->>T: resolve_clinical_entities("sharp stomach pain")
    T->>G: Lookup valid symptoms
    G-->>T: [Shula, Abdominal Pain]
    T-->>A: Resolved Symptoms
    A->>T: retrieve_diagnostic_evidence([Shula, Abdominal Pain])
    T->>G: Retrieve Diseases/Conditions
    G-->>T: [Amlapitta, Gastritis, ...]
    T-->>A: Ranked Candidates
    A->>T: get_diagnostic_clarification(candidates)
    T-->>A: "Do you experience sour belching?"
    A->>P: "Do you experience sour belching?"
    P->>A: "Yes, frequently."
    A->>T: explore_evidence_chain("Amlapitta")
    T-->>A: Evidence Bundle (Paths to Herbs)
    A->>P: Final Diagnostic Report with Evidence Chain
```

## System Instructions
The agent is explicitly instructed to:
1.  Prioritize clinical evidence over speculation.
2.  Reference both Ayurvedic and Medical insights.
3.  Maintain a strict evidence-driven diagnostic trail.
