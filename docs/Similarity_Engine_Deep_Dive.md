# Similarity Engine Deep Dive: Cross-Graph Alignment

The Similarity Engine is the core mechanism that allows the system to bridge the gap between Ayurvedic (GRAYU) and Medical (BODHI) graphs without pre-defined ontology mappings.

## Multi-Signal Architecture

Alignment is determined by a weighted combination of four independent signals. This ensemble approach ensures robustness even when terminology varies across systems.

| Signal | Name | Description | Source |
| :--- | :--- | :--- | :--- |
| **Signal 1** | **Semantic (E5)** | Dense vector similarity between "Entity Documents" (Name + Type + Symptoms). | `intfloat/multilingual-e5-small` |
| **Signal 2** | **Sparse (SPLADE)** | Sparse vector dot-product for lexical expansion and term matching. | `naver/splade-v2-distilbert` |
| **Signal 3** | **Structural (Graph)** | Jaccard similarity between 1-hop and 2-hop graph neighborhoods. | Neo4j Cypher Traversal |
| **Signal 4** | **Clinical (Symptom)** | Jaccard similarity between the sets of clinical manifestations/symptoms. | Domain-specific Extraction |

## 1. Semantic Signal (E5)
We convert each graph entity into a structured document:
`"Name: [Name]; Type: [Label]; Symptoms: [Symptom String]"`

The `embedding-gpu` sidecar calculates a 384-dimensional dense vector. High cosine similarity indicates that the entities are semantically equivalent even if named differently (e.g., *Aruchi* and *Anorexia*).

## 2. Sparse Signal (SPLADE)
SPLADE (Sparse Lexical and Expansion) handles terminology mismatches by expanding a concept into its related terms. For example, "Fever" might expand to include "pyrexia, temperature, febrile". This proxy for lexical overlap captures connections that exact string matching misses.

## 3. Structural Signal (Graph Context)
This signal relies on the "principle of context": similar concepts tend to have similar relationships.
*   **Method**: We retrieve all neighbors within 2 hops of both entities.
*   **Scoring**: The Jaccard similarity of these neighbor sets provides a structural score. If both *Jwara* and *Fever* are connected to *Headache*, *Thirst*, and *Heat*, their structural score increases.

## 4. Clinical Signal (Symptom Set)
This is the most clinically grounded signal.
*   **GRAYU**: Symptoms are extracted from the `symptoms` property string and `ASSOCIATED_WITH` relationship properties (Ayurvedic terms).
*   **BODHI**: Symptoms are identified as distinct nodes connected via the `PRESENT_IN` relationship.
*   **Scoring**: Set intersection over union (Jaccard) of the extracted symptoms.

## Synthesis & Classification
The four signals are bundled into an "Evidence Bundle" and passed to a Gemini synthesis layer (`src/synthesis/gemini_classifier.py`). Gemini acts as the final arbiter, classifying the relationship:

1.  **Exact Match**: Near-identical semantic and clinical profiles.
2.  **Close Match**: High similarity but minor deviations in context or symptoms.
3.  **Broader Match**: Entity A represents a more general category than Entity B.
4.  **Narrower Match**: Entity A is a specific subtype of Entity B.
5.  **Related Concept**: Shares significant context but describes a different clinical facet.
6.  **Unrelated**: Low scores across all signals.

## Data Flow for Pair Evaluation

```mermaid
graph TD
    Entity_A[GRAYU Entity]
    Entity_B[BODHI Entity]
    
    Entity_A --> E5
    Entity_B --> E5
    
    subgraph "Signal Ensemble"
        E5[Semantic E5]
        --> SPL[Sparse SPLADE]
        --> GPH[Structural Graph]
        --> SYM[Clinical Symptom]
    end
    
    SYM --> Bundle[Evidence Bundle]
    Bundle --> Gemini{Gemini Classifier}
    Gemini --> Result[Relationship Classification]
```
