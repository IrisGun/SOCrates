"""Download Microsoft GUIDE from Kaggle (CDLA-Permissive-2.0).

Real SOC alerts with analyst verdicts: TP / BP / FP. ~3.5 GB unzipped.
Needs a Kaggle token in ~/.kaggle/kaggle.json.

Usage: python -m socrates.download_guide
"""
import subprocess
import sys
from pathlib import Path

from socrates.paths import RAW

DATASET = "Microsoft/microsoft-security-incident-prediction"
OUT = RAW / "guide"
KAGGLE = Path(sys.executable).parent / "kaggle"  # CLI installed next to this python


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(KAGGLE), "datasets", "download", DATASET, "-p", str(OUT), "--unzip"], check=True)
    for f in sorted(OUT.iterdir()):
        print(f"{f.name:25} {f.stat().st_size / 1e9:.2f} GB")


if __name__ == "__main__":
    main()
