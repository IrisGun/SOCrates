"""Download raw Windows logs from OTRF Security-Datasets (MIT license).

Each zip is one attack recorded in a lab network, mixed with the
normal background activity of the machines.

Usage: python -m socrates.download
"""
import csv
import urllib.request

from socrates.paths import CONFIG, RAW

BASE_URL = "https://raw.githubusercontent.com/OTRF/Security-Datasets/master/"
# added in step 03: per-dataset metadata (description, tools, attacker's console)
METADATA_URL = BASE_URL + "datasets/atomic/_metadata/"


def read_manifest():
    with open(CONFIG / "datasets.csv", newline="") as f:
        return list(csv.DictReader(f))


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rows = read_manifest()
    for i, row in enumerate(rows, 1):
        out = RAW / f"{row['dataset']}.zip"
        if out.exists() and out.stat().st_size == int(row["size_bytes"]):
            continue
        urllib.request.urlretrieve(BASE_URL + row["path"], out)
        print(f"[{i}/{len(rows)}] {row['dataset']}")
    print(f"{len(rows)} files in {RAW}")

    meta_dir = RAW / "metadata"
    meta_dir.mkdir(exist_ok=True)
    with_id = [row for row in rows if row["otrf_id"]]  # 7 datasets have no OTRF id
    for row in with_id:
        out = meta_dir / f"{row['dataset']}.yaml"
        if not out.exists():
            urllib.request.urlretrieve(METADATA_URL + f"{row['otrf_id']}.yaml", out)
    print(f"{len(with_id)} metadata files in {meta_dir}")


if __name__ == "__main__":
    main()
