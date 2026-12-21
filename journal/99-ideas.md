# 99 - Ideas parking lot

> Ideas that are not a step yet. Parked here so they don't get lost.

## Idea 1: CTI report -> STIX graph, with an LLM  

_similar to the way we build an ontology schema(?) and turn them into a knowledge graph(?)_

**Problem.** Threat intel (CTI) arrives as free text: PDFs, blog posts.
STIX wants a graph: nodes (actor, malware, tool, indicator, technique) + edges (`uses`, `indicates`...).

```schema-based information extraction.
= NER (find the things) + relation extraction (find the links).
```

### Brainstormed pipeline: 4 stages (draft only)

| stage | job | note |
|---|---|---|
| 1. Ingest + chunk | read the doc, keep its structure (titles, tables) | Might need some normalization |
| 2. Nodes | LLM extracts entities into a fixed schema (JSON / Pydantic) | actor, malware, tool, vulnerability, indicator, technique |
| 3. Edges | give the nodes back to the LLM, ask for links | only links STIX allows: actor `uses` malware, indicator `indicates` malware |
| 4. Post-process | map behavior -> ATT&CK ID, build a valid STIX bundle | add IDs + required fields, validate with the `stix2` library |

### (Potential) painpoints & obstacles

| problem | what happens | (potential) solution |
|---|---|---|
| **Schema too big** | full STIX schema in the prompt -> token costly + error-prone for LLM (hallucination) | small schema (5-7 types) for the LLM, plain Python converts it to full STIX |
| **Fake ATT&CK IDs** | hundreds of techniques; the LLM guesses the wrong code `Txxxx` | RAG: LLM describes the behavior -> embedding search returns top-5 techniques -> LLM picks 1 |
| **Same thing, many names** | "APT28" = "Fancy Bear" = "this group" -> 3 nodes instead of 1 | entity registry across chunks, merge before building edges |
| **IOCs by LLM** | not the best choice to delegate this part purely & entirely to LLM | LLM only labels the role (C2 server? victim? example? --> need more thinking here) |

Rule of thumb: **regex for exact strings, retrieval for IDs, LLM for meaning.**

### Evaluation

Output = graph, so text metrics (BLEU, ROUGE) don't fit. Score two levels:
- **Node F1:** right entity + right type?
- **Edge (triplet) F1:** `(subject, relation, object)` counts as correct only if all 3 match the ground truth.
Others(?):
- **Deterministic way:** No expert to provide ground truth now -> Not feasible
- **LLM-as-a-Judge**: Add a decision model to evaluation itself (token saving than multimodal & reduce latency). BUT, for now, there is no budget for such API... :P

### Link to this repo

- Step 09 (graph): same shape, typed nodes + typed edges.
- Step 10 (LLM / RAG): the ATT&CK retrieval trick also works for labeling our alerts.
- Open question: ground-truth graphs for evaluation. Who labels them? (Same pain as step 03.)