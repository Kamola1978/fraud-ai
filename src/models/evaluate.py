"""Baholash: val va test metrikalari -> reports/metrics.json."""
import json

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, brier_score_loss,
                             confusion_matrix, roc_auc_score, roc_curve)

from src.config import PROCESSED, ROOT

MODELS = ROOT / "models"


def ranking(y, p):
    fpr, tpr, _ = roc_curve(y, p)
    return {
        "pr_auc": float(average_precision_score(y, p)),
        "roc_auc": float(roc_auc_score(y, p)),
        "recall_at_fpr1": float(tpr[fpr <= 0.01].max()),
        "brier": float(brier_score_loss(y, p)),
    }


def at_threshold(y, p, thr):
    tn, fp, fn, tp = confusion_matrix(y, p >= thr).ravel()
    return {
        "precision": float(tp / (tp + fp)) if tp + fp else 0.0,
        "recall": float(tp / (tp + fn)),
        "fpr": float(fp / (fp + tn)),
        "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn),
    }


def main():
    pipe = joblib.load(MODELS / "fraud_pipeline.joblib")
    thr = json.loads((MODELS / "threshold.json").read_text())["threshold"]
    names = ("train", "val", "test")
    tr, va, te = (pd.read_parquet(PROCESSED / f"{n}.parquet") for n in names)
    pre = pipe.named_steps["pre"]
    base = LogisticRegression(class_weight="balanced", max_iter=1000)
    base.fit(pre.transform(tr.drop(columns="Class")), tr["Class"])

    out = {"threshold": thr}
    for name, df in (("val", va), ("test", te)):
        X, y = df.drop(columns="Class"), df["Class"]
        p = pipe.predict_proba(X)[:, 1]
        pb = base.predict_proba(pre.transform(X))[:, 1]
        out[name] = {"lightgbm": {**ranking(y, p), **at_threshold(y, p, thr)},
                     "baseline": ranking(y, pb)}
    path = ROOT / "reports" / "metrics.json"
    path.write_text(json.dumps(out, indent=2))
    print(json.dumps(out["test"], indent=2))


if __name__ == "__main__":
    main()
