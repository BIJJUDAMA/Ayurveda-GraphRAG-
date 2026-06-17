# BODHI-S Graph Inventory

## Entity Inventory
| Node Label | Unique Count | Occurrences |
|---|---|---|
| Condition | 755 | 14056 |
| Speciality | 39 | 1558 |
| Symptom | 2582 | 10794 |

## Relationship Inventory
| Relationship Type | Count |
|---|---|
| HAS_PREREQUISITE | 53 |
| IS_INFLUENCED_BY | 1020 |
| PRESENT_IN | 10352 |
| RELATED_TO | 221 |
| TREATED_BY | 1558 |

## Property Inventory
### Node Properties
| Property Name | Types |
|---|---|
| id | str |
| type | str |

### Relationship Properties
| Property Name | Types |
|---|---|
| head | str |
| likelihood_condition_given_symptom | str |
| likelihood_symptom_given_condition | str |
| relation | str |
| relation_polarity | str |
| relation_strength | str |
| relation_type | str |
| strong_predictor | str |
| tail | str |
| weight | str |
