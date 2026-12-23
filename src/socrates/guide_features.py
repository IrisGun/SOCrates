"""GUIDE: evidence rows -> 1 row per incident (the unit that carries the label, step 05).

No label is used here. History features (past grade rates) need folds -> guide_model.py.

Usage: python -m socrates.guide_features
"""
import pandas as pd
import pyarrow.parquet as pq

from socrates.paths import PROCESSED

KEY = ["OrgId", "IncidentId"]
ENTITIES = ["DeviceId", "AccountObjectId", "IpAddress", "Sha256", "Url"]
COLS = KEY + ["AlertId", "Timestamp", "DetectorId", "AlertTitle", "Category", "MitreTechniques",
              "IncidentGrade", "EntityType", "EvidenceRole"] + ENTITIES


def load(split):
    df = pq.read_table(PROCESSED / f"guide_{split}.parquet", columns=COLS).to_pandas(strings_to_categorical=True)
    return df[df["IncidentGrade"] != ""]  # 3.2% of incidents have no grade


def n_techniques(df):
    # "T1078;T1110" -> distinct techniques per incident
    m = df.loc[df["MitreTechniques"] != "", KEY + ["MitreTechniques"]].drop_duplicates()
    m["MitreTechniques"] = m["MitreTechniques"].astype(str).str.split(";")
    return m.explode("MitreTechniques").groupby(KEY)["MitreTechniques"].nunique()


def counts(df, col):
    return df.groupby(KEY + [col], observed=True).size().unstack(fill_value=0).add_prefix(f"n_{col.lower()}_")


def build(df, placeholders):
    keys = [df[k] for k in KEY]
    g = df.groupby(KEY)
    first = df.sort_values("Timestamp").groupby(KEY)[["Timestamp", "DetectorId"]].first()

    f = pd.DataFrame({
        "grade": g["IncidentGrade"].first().astype(str),
        # size: one incident, many alerts / rules / kill-chain stages?
        "n_rows": g.size(),
        "n_alerts": g["AlertId"].nunique(),
        "n_detectors": g["DetectorId"].nunique(),
        "n_titles": g["AlertTitle"].nunique(),
        "n_categories": g["Category"].nunique(),
        "n_entity_types": g["EntityType"].nunique(),
        "impacted_share": (df["EvidenceRole"] == "Impacted").groupby(keys).mean(),
        # time ("start" is for splitting, not a feature)
        "start": first["Timestamp"],
        "span_min": (g["Timestamp"].max() - g["Timestamp"].min()).dt.total_seconds() / 60,
        "hour": first["Timestamp"].dt.hour,
        "weekday": first["Timestamp"].dt.day_of_week,
        # which rule fired first, and how common that rule is
        "detector": first["DetectorId"],
    })
    f["n_techniques"] = n_techniques(df).reindex(f.index).fillna(0)

    # distinct real entities; placeholder ID = "missing" (step 05)
    for col in ENTITIES:
        f[f"n_{col.lower()}"] = df[col].where(df[col] != placeholders[col]).groupby(keys).nunique()

    f = f.join(counts(df, "Category")).join(counts(df, "EntityType"))
    return f.fillna({c: 0 for c in f.columns if c.startswith("n_")})


def main():
    train = load("train")
    placeholders = {col: train[col].mode()[0] for col in ENTITIES}  # learned on train only
    f_train = build(train, placeholders)
    del train  # RAM
    f_test = build(load("test"), placeholders)

    # how common the first rule is, counted on train
    detector_freq = f_train["detector"].value_counts()
    f_test = f_test.reindex(columns=f_train.columns, fill_value=0)  # same columns as train
    for split, f in [("train", f_train), ("test", f_test)]:
        f["detector_freq"] = f["detector"].map(detector_freq).fillna(0)
        f.to_parquet(PROCESSED / f"guide_incidents_{split}.parquet")
        print(f"{split}: {f.shape}")


if __name__ == "__main__":
    main()
