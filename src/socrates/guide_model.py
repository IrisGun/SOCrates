"""GUIDE incidents: history features + model.

History = past grade mix per detector / per org (target encoding).
It uses labels, so: out-of-fold on train, train-only for test. Else the label leaks in.
"""
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import KFold

from socrates.paths import PROCESSED

CLASSES = ["BenignPositive", "FalsePositive", "TruePositive"]
SHORT = {"BenignPositive": "bp", "FalsePositive": "fp", "TruePositive": "tp"}
HISTORY = ["detector", "OrgId"]
SMOOTH = 20  # a detector seen 3 times should not get a 100% TP rate


def load_incidents(split):
    return pd.read_parquet(PROCESSED / f"guide_incidents_{split}.parquet").reset_index()


def learn_history(fit):
    """Share of each grade per detector / per org, learned on `fit`. Small tables: saved with the model."""
    onehot = pd.get_dummies(fit["grade"])[CLASSES].astype(float)
    prior = onehot.mean()
    table = {"prior": prior}
    for col in HISTORY:
        table[col] = (onehot.groupby(fit[col]).sum() + SMOOTH * prior).div(fit.groupby(col).size() + SMOOTH, axis=0)
    return table


def history(table, apply):
    parts = []
    for col in HISTORY:
        rates = table[col].reindex(apply[col]).fillna(table["prior"])  # unseen value -> overall mix
        rates.index = apply.index
        parts.append(rates.rename(columns=lambda c: f"{col.lower()}_{SHORT[c]}"))
    return pd.concat(parts, axis=1)


def history_oof(f, folds=5):
    # each incident gets rates learned without its own label
    parts = [history(learn_history(f.iloc[a]), f.iloc[b]) for a, b in KFold(folds, shuffle=True, random_state=0).split(f)]
    return pd.concat(parts).loc[f.index]


def feature_columns(f):
    # raw ids are labels, not quantities: a tree would split on "detector < 412"
    return [c for c in f.columns if c not in ("grade", "OrgId", "IncidentId", "detector", "start")]


def make_model():
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.1, random_state=0)
