# 00 - Problem framing

> Starting point: "How can ML and AI help a SOC?"
> Knowledge level: I can spell SOC. That's it.

## Glossary

| term | meaning | ML / data view |
|---|---|---|
| **SOC** | `Security Operations Center` A team that watches company machines for attacks. | The end user of the model. |
| **EDR** | `Endpoint Detection & Response` An agent on each machine. Logs what programs do: start, open files, connect. | The data source: a stream of events. |
| **SIEM** | `Security Information & Event Management` Central log storage + detection rules. When a rule matches, it fires an **alert**. | Data warehouse + rule engine. |
| **Analyst** | The human who checks each alert: real attack (TP) or not (FP)? | The labeler. --> expensive ground truth. |
| **Triage** | Deciding which alerts matter and which one to check first. | A ranking problem. |
| **MITRE ATT&CK** | A free public list of what attackers do, sorted in 3 levels: tactic -> technique -> sub-technique. | A ready-made label set with a hierarchy. |
| **Tactic** | *What* the attacker wants at this stage. Example: Credential Access = steal passwords. There are 14. | Coarse label (14 classes). |
| **Technique / Sub-technique** | *How* the attacker does it. Example: `T1003` = steal passwords from the OS, `T1003.001` = read them from the memory of `lsass.exe`. | Fine-grained label. |
| **TTP** | Tactics, Techniques and Procedures: the usual way one attacker works. | A behavior pattern. Hard for the attacker to change. |
| **IOC** (Indicator of Compromise) | One concrete trace of an attack: an IP, a domain, a file hash, a registry key. | One feature value. Easy to match, but also easy for the attacker to change. |
| **Threat intel (CTI)** | Reports about attackers: who, whom, how. Mostly free text (PDFs, blogs). | Unstructured text. An LLM can pull out IOCs and techniques into a fixed format. |
| **STIX** | A standard format to share threat intel. Things (malware, attacker, IOC...) + links between them. | A graph: nodes + edges. |
| **TAXII** | The protocol to send STIX data from one system to another. | The API. STIX = data, TAXII = delivery. |
| **QRadar / Splunk** | Two popular SIEM products. Each uses its own field names. | Same data, different column names -> map them into one common schema. |
| **Sigma** | A standard format to write detection rules that work in any SIEM. | A rule = a hand-written if/else classifier. |

How these connect to this repo:
- ATT&CK gives the labels: each OTRF dataset is tagged with one technique.
- Step 02 (normalize) does the same job as mapping QRadar/Splunk fields into one schema.
- Step 09 (graph) uses the same idea as STIX: things = nodes, relations = edges.
- Step 10 (LLM) reads threat reports and pulls out IOCs and techniques into a fixed format.

## What the reading says

The same chain shows up again and again:

```
too many alerts -> most are false positives -> alert fatigue
                -> real attacks get missed in the noise
```

- Practitioners report high false positivVe rates and say every alert still needs manual checking. The word "false positive" itself is used loosely.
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

## Heads up: two datasets, not one

> **OTRF** = raw EDR logs, **no labels** -> steps 01-04, 07, 09.
> **Microsoft GUIDE** = real alerts, **analyst labels (TP / BP / FP)** -> steps 05, 06, 11.
>
> Different data. No shared key. Labels and models do **not** transfer. Common ground: MITRE ATT&CK.

## Roadmap

| step | topic | data | format | check |
|---|---|---|---|---|
| 01 | Raw data | OTRF | notebook | done |
| 02 | Normalize | OTRF | `.py` | done |
| 03 | Labeling (weak) | OTRF | `.py` + notebook | paused |
| 04 | Feature engineering | OTRF | `.py` + notebook | WIP |
| 05 | Metric, split, baseline | GUIDE | `.py` + notebook | done |
| 06 | Classification | GUIDE | `.py` + notebook | done (first pass) |
| 07 | Anomaly detection | OTRF | `.py` |
| 08 | Security analytics + fraud comparison (if any) | both | `.py` + notebook |
| 09 | Graph modeling (if any) | OTRF | `.py` + notebook |
| 10 | LLM, embeddings, RAG (if any) | both | `.py` |
| 11 | MLOps: drift, data quality | GUIDE | `.py` |

Notebooks = exploration. Anything that runs more than once = `src/socrates/`
