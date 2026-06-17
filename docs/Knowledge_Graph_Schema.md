# Knowledge Graph Schema: Unified Domain Model

This project integrates three independent clinical knowledge domains into a single Neo4j instance. To prevent ID collisions and ensure domain separation, every entity is prefixed according to its source.

## Unified ID Strategy
*   **GRAYU**: Prefixed with `GR_` (e.g., `GR_13480`).
*   **BODHI-M**: Prefixed with `BM_` (e.g., `BM_1818`).
*   **BODHI-S**: Prefixed with `BS_` (e.g., `BS_755`).

---

## 1. GRAYU Domain (Ayurvedic)
Focused on classical Ayurvedic knowledge, linking diseases to therapeutic formulations and medicinal plants.

### Major Nodes
*   **Disease**: Primary diagnostic entity.
    *   *Properties*: `name`, `symptoms` (string), `no_of_symptoms` (int).
*   **Formulation**: Complex Ayurvedic recipes.
    *   *Properties*: `name`, `dosage`, `preparation_method`.
*   **Plant**: Individual medicinal herbs.
    *   *Properties*: `name`.

### Key Relationships
*   `(:Formulation)-[:ASSOCIATED_WITH]->(:Disease)`: Links a recipe to its clinical indication.
    *   *Property*: `Ayurvedic_term` (specific clinical manifestation).
*   `(:Formulation)-[:INGREDIENT_OF]->(:Plant)`: Links a formulation to its constituent herbs.
    *   *Property*: `part_used`, `quantity`.
*   `(:Plant)-[:TREATMENT_FOR]->(:Disease)`: Direct evidence of a plant treating a condition.
    *   *Property*: `Source_db`, `pharmacopoeia_ref`.

---

## 2. BODHI-S Domain (Medical Clinical)
Models the relationship between clinical conditions and their observable symptoms.

### Major Nodes
*   **Condition**: Medical diagnosis/condition.
*   **Symptom**: Discrete clinical sign or manifestation.
*   **Speciality**: Medical field related to the condition.

### Key Relationships
*   `(:Symptom)-[:PRESENT_IN]->(:Condition)`: The primary clinical link.
    *   *Property*: `likelihood_symptom_given_condition`, `relation_strength`.
*   `(:Condition)-[:TREATED_BY]->(:Speciality)`: Organizational link.

---

## 3. BODHI-M Domain (Medical Concepts)
Models high-level medical concepts, drug actions, and monitoring protocols.

### Major Nodes
*   **Concept**: General medical or pathological concept.
*   **Drug**: Pharmaceutical agent.
*   **LabInvestigation**: Monitoring or diagnostic test.

### Key Relationships
*   `(:Concept)-[:CHILD_OF]->(:Concept)`: Hierarchical taxonomy.
*   `(:Concept)-[:TREATED_BY]->(:Drug)`: Therapeutic link.
*   `(:Concept)-[:IMPACTS]->(:LabInvestigation)`: Physiological monitoring link.

---

## Domain Interaction Map

The domains are logically separate but semantically connected via the **Similarity Engine**.

```mermaid
graph TD
    subgraph GRAYU [Ayurvedic Domain]
        GR_D[Disease] --- GR_F[Formulation]
        GR_F --- GR_P[Plant]
        GR_P --- GR_D
    end
    
    GRAYU --> BODHI_S
    
    subgraph BODHI_S [Medical Clinical]
        BS_C[Condition] --- BS_S[Symptom]
        BS_C --- BS_SP[Speciality]
    end
    
    BODHI_S --> BODHI_M
    
    subgraph BODHI_M [Medical Concepts]
        BM_C[Concept] --- BM_D[Drug]
        BM_C --- BM_L[LabInvestigation]
    end
    
    %% Semantic Bridges (Runtime)
    GR_D -. "Similarity Engine" .-> BS_C
    GR_D -. "Similarity Engine" .-> BM_C
    GR_D -. "Similarity Engine" .-> BS_S
```
