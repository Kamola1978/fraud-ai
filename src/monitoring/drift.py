"""Drift tahlili: etalon va joriy oyna (PSI + KS), Evidently hisobot, qayta o'qitish triggeri."""
import datetime
import json

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp

from src.config import ROOT

MODELS = ROOT / "models"
REPORTS = ROOT / "reports"
PSI_LIMIT, MIN_FEATURES = 0.2, 3  # alert: PSI > 0.2 kamida 3 ta xususiyatda


def psi(ref, cur, bins=10):
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    if len(edges) < 3:
        return 0.0
    edges[0], edges[-1] = -np.inf, np.inf
    r = np.clip(np.histogram(ref, edges)[0] / len(ref), 1e-6, None)
    c = np.clip(np.histogram(cur, edges)[0] / len(cur), 1e-6, None)
    return float(np.sum((c - r) * np.log(c / r)))


def drift_table(ref, cur):
    rows = [{"feature": f, "psi": psi(ref[f].to_numpy(), cur[f].to_numpy()),
             "ks_pvalue": float(ks_2samp(ref[f], cur[f]).pvalue)} for f in ref.columns]
    return pd.DataFrame(rows).sort_values("psi", ascending=False).reset_index(drop=True)


def shifted(df):
    """Firibgarlik hujumini taqlid qiladi: V4 oshadi, V10/V12/V14 kamayadi, summa x3."""
    out = df.copy()
    for col, delta in {"V4": 2.0, "V10": -2.0, "V12": -2.0, "V14": -2.0}.items():
        if col in out.columns:
            out[col] = out[col] + delta
    if "Amount" in out.columns:
        out["Amount"] = out["Amount"] * 3
    return out


def load_reference():
    info = json.loads((MODELS / "model_info.json").read_text())
    ref = pd.read_parquet(MODELS / "reference_data.parquet")
    cols = [c for c in info["input_columns"] if c in ref.columns]
    return ref[cols].reset_index(drop=True)


def evidently_html(ref, cur, path):
    """Evidently pandas 3 bilan mos emas: hisobot alohida muhitda tuziladi."""
    return "Evidently alohida muhitda tuziladi (src.monitoring.evidently_report)"


def main():
    data = load_reference()
    half = len(data) // 2
    ref = data.iloc[:half].reset_index(drop=True)
    normal = data.iloc[half:].reset_index(drop=True)
    cur_shifted = shifted(normal)

    out = {}
    for name, cur in [("normal_oyna", normal), ("siljitilgan_oyna", cur_shifted)]:
        t = drift_table(ref, cur)
        n = int((t["psi"] > PSI_LIMIT).sum())
        out[name] = {"drifted_features": n, "alert": n >= MIN_FEATURES,
                     "top": t.head(8).round(4).to_dict("records")}
        print(f"\n=== {name}: PSI > {PSI_LIMIT} bo'lgan xususiyatlar = {n} | ALERT = {n >= MIN_FEATURES} ===")
        print(t.head(8).round(3).to_string(index=False))

    REPORTS.mkdir(parents=True, exist_ok=True)
    out["evidently"] = evidently_html(ref, cur_shifted, REPORTS / "drift_report.html")
    print("\nHTML hisobot:", out["evidently"])
    (REPORTS / "drift_report.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    if out["siljitilgan_oyna"]["alert"]:
        trig = {"retrain": True, "time": datetime.datetime.now().isoformat(timespec="seconds"),
                "reason": f"{out['siljitilgan_oyna']['drifted_features']} ta xususiyatda PSI > {PSI_LIMIT}"}
        (REPORTS / "retrain_trigger.json").write_text(json.dumps(trig, indent=2))
        print("QAYTA O'QITISH TRIGGERI:", trig["reason"])


if __name__ == "__main__":
    main()
