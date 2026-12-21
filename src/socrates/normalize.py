"""Raw Sysmon JSON -> one table with a fixed schema.

Grain: 1 row = 1 Sysmon event.
Shape of every row: who (a process) --event_type--> what (a target).
Evidence for each rule: notebooks/02_normalize.ipynb

Usage: python -m socrates.normalize
"""
import json
import zipfile

import pandas as pd

from socrates.paths import RAW, PROCESSED

SYSMON = "Microsoft-Windows-Sysmon/Operational"

# EventID -> readable name (Sysmon docs)
EVENT_TYPES = {
    1: "process_create", 2: "file_time_change", 3: "network_connect",
    4: "sysmon_state", 5: "process_terminate", 6: "driver_load",
    7: "image_load", 8: "create_remote_thread", 9: "raw_disk_read",
    10: "process_access", 11: "file_create", 12: "registry_key",
    13: "registry_value_set", 14: "registry_rename", 15: "file_stream",
    17: "pipe_create", 18: "pipe_connect", 19: "wmi_filter",
    20: "wmi_consumer", 21: "wmi_binding", 22: "dns_query",
    23: "file_delete", 24: "clipboard", 25: "process_tampering",
    26: "file_delete_logged", 28: "file_block_shredding", 255: "error",
}

# H2: "what" lives in 8 different raw fields -> one (target_type, target) pair
TARGETS = {
    2: ("file", "TargetFilename"),
    6: ("driver", "ImageLoaded"),
    7: ("dll", "ImageLoaded"),
    8: ("process", "TargetImage"),
    9: ("device", "Device"),
    10: ("process", "TargetImage"),
    11: ("file", "TargetFilename"),
    12: ("registry", "TargetObject"),
    13: ("registry", "TargetObject"),
    14: ("registry", "TargetObject"),
    15: ("file", "TargetFilename"),
    17: ("pipe", "PipeName"),
    18: ("pipe", "PipeName"),
    22: ("domain", "QueryName"),
    23: ("file", "TargetFilename"),
    26: ("file", "TargetFilename"),
    28: ("file", "TargetFilename"),
}


# H7: values that look like data but mean "unknown"
ZERO_GUID = "00000000-0000-0000-0000-000000000000"
PLACEHOLDERS = {"-", "<unknown process>", "&lt;unknown process&gt;"}


def first(e, *fields):
    # H1: one concept, several field names -> take whichever is present
    for f in fields:
        if e.get(f):
            return e[f]
    return None


def clean_guid(value):
    # H3: GUIDs are hex, so case carries no information -> lower-case, drop braces
    if not value:
        return None
    guid = value.strip("{}").lower()
    # H7: all-zero GUID = unknown process -> missing, else groupby merges unrelated processes
    return None if guid == ZERO_GUID else guid


def to_row(dataset, e):
    event_id = e["EventID"]
    target_type, target_field = TARGETS.get(event_id, (None, None))
    target = e.get(target_field) if target_field else None
    if event_id == 3:  # network: target = ip:port, split over two fields
        target_type = "ip"
        target = f"{e.get('DestinationIp')}:{e.get('DestinationPort')}"

    return {
        "dataset": dataset,
        "ts": e.get("UtcTime"),
        "host": e.get("Hostname"),  # H4: kept as-is, short names would merge different labs
        "event_id": event_id,
        "event_type": EVENT_TYPES.get(event_id, "other"),
        # who
        "process_guid": clean_guid(first(e, "ProcessGuid", "SourceProcessGuid", "SourceProcessGUID")),
        "image": first(e, "Image", "SourceImage"),
        "user": first(e, "User", "SourceUser"),
        # parent -> child (process_create only)
        "command_line": e.get("CommandLine"),
        "integrity": e.get("IntegrityLevel"),
        "parent_guid": clean_guid(e.get("ParentProcessGuid")),
        "parent_image": e.get("ParentImage"),
        "parent_command_line": e.get("ParentCommandLine"),
        # what
        "target_type": target_type,
        "target": target,
        "target_guid": clean_guid(first(e, "TargetProcessGuid", "TargetProcessGUID")),
        # one column = one meaning, even if mostly empty
        "granted_access": e.get("GrantedAccess"),  # process_access: what rights were asked for
        "registry_value": e.get("Details"),        # registry_value_set: the value written
        "signed": e.get("Signed"),                 # image_load: is the DLL signed
    }


def read_sysmon(path):
    rows = []
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            for line in z.read(name).decode("utf-8", "replace").splitlines():
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:  # empty lines
                    continue
                if e.get("Channel") == SYSMON:
                    rows.append(to_row(path.stem, e))
    return rows


def main():
    rows = []
    for path in sorted(RAW.glob("*.zip")):
        rows.extend(read_sysmon(path))

    events = pd.DataFrame(rows)
    # H5: time arrives as text -> datetime, so we can sort and cut time windows
    events["ts"] = pd.to_datetime(events["ts"], utc=True, errors="coerce")
    events = events.sort_values(["dataset", "ts"]).reset_index(drop=True)
    # H6: exact duplicates are NOT dropped, see the notebook
    # H7: placeholders -> real missing values
    for col in ["image", "user", "parent_image", "parent_command_line", "target"]:
        events.loc[events[col].isin(PLACEHOLDERS), col] = None

    PROCESSED.mkdir(parents=True, exist_ok=True)
    out = PROCESSED / "events.parquet"
    events.to_parquet(out, index=False)
    print(f"{len(events):,} events x {events.shape[1]} columns -> {out}")


if __name__ == "__main__":
    main()
