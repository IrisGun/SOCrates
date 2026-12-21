# 03 - Labeling

> 0 labels, 106 incident stories, no time to read them. Let rules do it.

**Status: paused.** No labels built yet. Moving on to features (they don't need labels); back here later.

## Setup

- Dataset name != label (1 class only).
- Source of truth: OTRF metadata, `adversary_view` = attacker's console (105/113).
- Grain: 1 label per process `(dataset, process_guid)`.

## Idea: weak supervision

```
rules -> seeds (is_attack = 1) -> spread to children -> rest = 0
```

| rule | signal | datasets hit |
|---|---|---|
| R1 | `.exe` named in `adversary_view` | 27 |
| R2 | PowerShell `-enc <base64>` (Empire) | 11 |
| R3 | program runs from Desktop / Downloads / Temp | 47 |
| any | | **66 / 113** |

Known issues: R1 also hits victims (`lsass.exe`), R2 misses Empire agents started before logging, R3 hits real installers.

## Policy

- Match the actor column only (bystanders touch attacker files too).
- Spread down to children, never up to parents.
- Keep `label_source` per label.
- 0 = "no evidence", not "clean".
- 47 datasets with no seed -> `no_seed`, out of train/eval for now.

## Decision: delegate seed finding to AI!

Rules can't guarantee a comprehensive labeling for now and need hand-tuning per tool. Reading 106 stories by hand = no time.

```
per dataset: adversary_view + process list (image, command_line, parent)
  -> LLM picks the attacker's processes + 1-line reason
  -> spread to children (same policy) -> labels
```

- Rules R1-R3 = baseline to cross-check the LLM.
- Spot-check a sample by hand. Disagreements LLM vs rules -> look first.
- Keep `label_source = llm` so AI labels stay traceable.

## Expect

Noisy labels both ways, tiny positive class.
