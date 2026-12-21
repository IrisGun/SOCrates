# SOCrates

> "I know that I know nothing." Then I opened the logs.

Data science and LLMs for SOC alert triage, built one step at a time
on real Windows attack logs.

Each step = code + a journal entry (question, findings, decisions).

| step | topic | journal |
|---|---|---|
| 00 | Problem framing | [00](journal/00-problem-framing.md) |
| 01 | Raw data | [01](journal/01-raw-data.md) |

## Setup

```bash
uv venv .venv
uv pip install --python .venv/bin/python -e ".[notebook]"
source .venv/bin/activate
python -m socrates.download        # 113 datasets, 57 MB -> data/raw/
python -m socrates.normalize       # normalize into one table.
jupyter lab notebooks/
```

Data: [OTRF Security-Datasets](https://github.com/OTRF/Security-Datasets) (MIT).
