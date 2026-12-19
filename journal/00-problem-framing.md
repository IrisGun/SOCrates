# 00 - Problem framing

> Starting point: "How can ML and AI help a SOC?"
> Knowledge level: I can spell SOC. That's it.

## Glossary (built while reading)

| term | meaning |
|---|---|
| **SOC** | Security Operations Center. A team that watches company machines for attacks. |
| **EDR** | An agent on each machine. Logs what programs do: start, open files, connect. |
| **SIEM** | Central log storage + detection rules. When a rule matches, it fires an **alert**. |
| **Analyst** | The human who checks each alert: real attack or not? |
| **False positive (FP)** | An alert about something harmless. A false alarm. |
| **Triage** | Deciding which alerts matter and which one to check first. |

## What the reading says

The same chain shows up again and again:

```
too many alerts -> most are false positives -> analysts get tired (alert fatigue)
                -> real attacks get missed in the noise
```

- Practitioners report high false positive rates and say every alert still needs
  manual checking. The word "false positive" itself is used loosely.
  ([Alahmadi et al., USENIX Security 2022, "99% False Positives"](https://usenix.org/conference/usenixsecurity22/presentation/alahmadi))
- Industry surveys say analysts ignore alerts when the queue is full.
  ([IDC/FireEye survey, via Cybersecurity Dive](https://www.cybersecuritydive.com/news/security-alert-analyst-SOC-idc-fireeye/595111/))
  Caveat: vendor surveys, from companies that sell SOC tools.
- Research systems learn from past analyst decisions and rank or filter alerts.
  ([AACT, arXiv 2505.09843](https://arxiv.org/abs/2505.09843),
  [Carbon Filter, arXiv 2405.04691](https://arxiv.org/abs/2405.04691))
- Alert data from real SOCs is usually private, which slows down research.
  ([Sandia report](https://www.osti.gov/servlets/purl/1505905))

## So what should the system do?

Translate each pain into a data problem:

| pain | data science view | what the system needs | step |
|---|---|---|---|
| too many raw events | low signal-to-noise | clean, aggregate, reduce | 02, 04 |
| no one has time to label | label scarcity | weak supervision | 03 |
| too many false positives | low precision | **rank** alerts by risk, not just fire them | 05, 06 |
| rules miss new attacks | no labels for the unknown | anomaly detection | 07 |
| one alert = one event, no story | missing context | link events: analytics, graphs, LLM summaries | 08, 09, 10 |
| software and attackers change | non-stationary data | monitor drift, retrain | 11 |

Fraud detection looks like a cousin of this problem: rare positives, an adversary who
adapts, and a graph of accounts. Compared in step 08.

## Roadmap

| step | topic | format |
|---|---|---|
| 01 | Raw data | notebook |
| 02 | Normalize | `.py` |
| 03 | Labeling | `.py` + notebook |
| 04 | Feature engineering | `.py` + notebook |
| 05 | Evaluation | `.py` |
| 06 | Classification | `.py` |
| 07 | Anomaly detection | `.py` |
| 08 | Security analytics + fraud comparison | `.py` + notebook |
| 09 | Graph modeling | `.py` + notebook |
| 10 | LLM, embeddings, RAG | `.py` |
| 11 | MLOps: drift, data quality | `.py` |

Notebooks = exploration. Anything that runs more than once = `src/socrates/`.
