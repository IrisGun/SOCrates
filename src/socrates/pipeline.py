"""GUIDE pipeline: raw csv -> parquet -> incident features -> model -> test metrics.

Data steps skip when their output exists. Training runs every time.

Usage: python -m socrates.pipeline
"""
import json
from datetime import datetime, timezone

import joblib
import pandas as pd
from sklearn.metrics import f1_score, recall_score

from socrates import download_guide, guide, guide_features
from socrates.guide_model import feature_columns, history, history_oof, learn_history, load_incidents, make_model
from socrates.paths import MODELS, PROCESSED, RAW, REPORTS

DATA_STEPS = [
    (RAW / "guide" / "GUIDE_Train.csv", download_guide.main),
    (PROCESSED / "guide_train.parquet", guide.main),
    (PROCESSED / "guide_incidents_train.parquet", guide_features.main),
]


def train(f):
    features = feature_columns(f)
    X = pd.concat([f[features], history_oof(f)], axis=1)
    return {"model": make_model().fit(X, f["grade"]), "features": features, "history": learn_history(f)}


def predict_proba(bundle, f):
    X = pd.concat([f[bundle["features"]], history(bundle["history"], f)], axis=1)
    return pd.DataFrame(bundle["model"].predict_proba(X), columns=bundle["model"].classes_, index=f.index)


def scores(y, pred):
    tp = recall_score(y, pred, labels=["TruePositive"], average=None)[0]
    return {"macro_f1": round(f1_score(y, pred, average="macro"), 3), "tp_recall": round(tp, 3), "n": len(y)}


def main():
    for output, step in DATA_STEPS:
        if not output.exists():
            print(f"-> {step.__module__}")
            step()

    train_f, test_f = load_incidents("train"), load_incidents("test")
    print("-> train")
    bundle = train(train_f)

    pred = predict_proba(bundle, test_f).idxmax(axis=1)
    seen = test_f["OrgId"].isin(train_f["OrgId"])  # new org = no history (step 06)
    metrics = {
        "run": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "test": scores(test_f["grade"], pred),
        "test_known_orgs": scores(test_f["grade"][seen], pred[seen]),
        "test_new_orgs": scores(test_f["grade"][~seen], pred[~seen]) if (~seen).any() else None,
    }

    MODELS.mkdir(exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    joblib.dump(bundle, MODELS / "guide.joblib")
    (REPORTS / "metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
