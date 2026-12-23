"""Score incidents with the saved model -> triage queue, most likely real attack first.

Usage: python -m socrates.score [split]    (default: test)
"""
import sys

import joblib

from socrates.guide_model import load_incidents
from socrates.paths import MODELS, PROCESSED
from socrates.pipeline import predict_proba


def main(split="test"):
    bundle = joblib.load(MODELS / "guide.joblib")
    f = load_incidents(split)
    proba = predict_proba(bundle, f)

    queue = f[["OrgId", "IncidentId", "n_alerts"]].assign(
        pred=proba.idxmax(axis=1),
        p_tp=proba["TruePositive"].round(3),
    ).sort_values("p_tp", ascending=False)
    queue.to_parquet(PROCESSED / f"queue_{split}.parquet", index=False)
    print(queue.head(10).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
