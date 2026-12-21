# 01 - Raw data

> Step 1 of every data project: open the file and see what is actually in it.

Code: `src/socrates/download.py`, `notebooks/01_raw_data.ipynb`

## Where the data comes from

> **Heads up:** this is dataset 1 of 2, and it has no labels.
> The labeled one (Microsoft GUIDE, real SOC alerts) comes in at step 05. Why: [00](00-problem-framing.md).

[OTRF Security-Datasets](https://github.com/OTRF/Security-Datasets), formerly called
**Mordor**, part of the Open Threat Research Forge (MIT license).
The authors run real attack techniques in a small Windows lab and record the logs.
Each recording is mapped to **MITRE ATT&CK**, a public catalog of attacker
techniques (e.g. `T1003.001` = dump the memory of the process that stores passwords).

## Why this data

Constraint from step 00: real SOC alert data is mostly private. So I need a public
substitute. Checklist:

| need | this dataset |
|---|---|
| endpoint logs (what EDR sees), not only network traffic | Sysmon logs from Windows hosts |
| real attacks, not synthetic rows | real tools run in a lab |
| benign noise mixed in (otherwise "detect the attack" is too easy) | background activity is recorded too |
| something to check labels against | each file = one known ATT&CK technique |
| fits on a laptop | 113 files, 57 MB |
| free to use | MIT |

Not perfect: a lab has few users and little "normal" behavior. Noted, moving on.

## Input

113 zips. JSON Lines: 1 line = 1 event. 774,034 events.

## Findings

**1. Multiple log sources in one file.** Sysmon = 72%. The rest is Security + PowerShell.
Scope for now: Sysmon only (it records *which process did what*).

**2. Class imbalance, in the event types.**

| event type | share |
|---|---|
| process_access (10) | 44.7% |
| registry_key (12) | 26.5% |
| image_load (7) | 13.4% |
| registry_value_set (13) | 11.5% |
| the other 23 types | 3.9% |
| ...incl. process_create (1) | 0.3% |

4 types = 96% of rows. process_create (command line, parent, user) = 0.3%.

**3. Schema depends on the event type.** 147 columns in one file, 101 of them < 10% filled.
Only 9 fields are shared by all types (metadata). Every event still fits one pattern:

```
who (a process)  --action-->  what (process / file / registry key / DLL / IP / domain)
```

Same idea, different column names: `Image` vs `SourceImage`, `TargetImage` vs
`TargetFilename` vs `TargetObject` vs `DestinationIp`...

**4. Primary key.** Windows reuses PIDs: 15 PIDs map to 2+ processes on the same host.
`ProcessGuid` is unique -> key.

**5. Data quality.**

| issue | example |
|---|---|
| empty lines | 16 |
| one value, two spellings | `Security` / `security` |
| one field, two names | `ProcessId` / `ProcessID` |
| one host, two names | `WORKSTATION5` / `WORKSTATION5.theshire.local` |
| time span | 2019 -> 2023 |

## Decisions

- Keep Sysmon only.
- Key = `ProcessGuid`.
- Step 02: map all event types into one table: `who | action | what`.

## Notes for later

- `who -> what` is a graph: processes = nodes, events = edges. (step 09)
- Data spans 5 years and several labs -> the distribution shifts over time.
  Train on 2020, test on 2022 = free drift experiment. (step 11)
- If features count events per process, the 96% noisy types dominate the counts.
  Raw counts are not enough. (step 04)
