# Similarity Engine Deep Dive: Cross-Graph Alignment

The Similarity Engine is the core mechanism that allows the system to bridge the gap between Ayurvedic (GRAYU) and Medical (BODHI) graphs without pre-defined ontology mappings.

## Multi-Signal Architecture

Alignment is determined by a combination of independent signals. This ensemble approach ensures robustness even when terminology varies across systems.

| Signal | Name | Description | Implementation |
| :--- | :--- | :--- | :--- |
| **Signal 1** | **Semantic** | Dense vector similarity between "Entity Documents". | `semantic_e5.py` |
| **Signal 2** | **Sparse** | Sparse vector dot-product for lexical expansion. | `sparse_splade.py` |
| **Signal 3** | **Structural** | Jaccard similarity between graph neighborhoods. | `graph_context.py` |
| **Signal 4** | **Clinical** | Jaccard similarity between clinical manifestation sets. | `symptom_set.py` |

## 1. Semantic Signal
We convert each graph entity into a structured document. The `embedding-gpu` sidecar calculates a dense vector. High cosine similarity indicates that the entities are semantically equivalent even if named differently.

## 2. Sparse Signal
Sparse Lexical and Expansion handles terminology mismatches by expanding a concept into its related terms. This proxy for lexical overlap captures connections that exact string matching misses.

## 3. Structural Signal (Graph Context)
This signal relies on the "principle of context": similar concepts tend to have similar relationships.

## 4. Clinical Signal (Symptom Set)
This is the most clinically grounded signal, evaluating the intersection of clinical manifestations identified in both domains.

## Synthesis & Classification
The signals are bundled into an "Evidence Bundle" and passed to a Gemini AI synthesis layer (`src/synthesis/gemini_classifier.py`). Gemini acts as the final arbiter, classifying the relationship.

## Data Flow for Pair Evaluation

```mermaid
graph TD
    Entity_A[GRAYU Entity]
    Entity_B[BODHI Entity]
    
    Entity_A --> Signals
    Entity_B --> Signals
    
    subgraph "Signal Ensemble"
        Signals[Multi-Signal Engine]
    end
    
    Signals --> Bundle[Evidence Bundle]
    Bundle --> Gemini{Gemini AI Classifier}
    Gemini --> Result[Relationship Classification]
```
