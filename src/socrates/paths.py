from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config"                    # dataset manifest
RAW = ROOT / "data" / "raw"                 # input: raw zips, as downloaded
PROCESSED = ROOT / "data" / "processed"     # output: clean parquet tables
MODELS = ROOT / "models"                    # trained model + history tables
REPORTS = ROOT / "reports"                  # metrics per run
