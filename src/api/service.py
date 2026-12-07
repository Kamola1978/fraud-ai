"""Model xizmati: yuklash, tez preprocessing, bashorat va sabablar (SHAP)."""
import json
import os
from pathlib import Path

import joblib
import numpy as np

from src.config import ROOT
from src.features.build import NUM_COLS, V_COLS


class ModelService:
    def __init__(self, models_dir=None):
        d = Path(models_dir or os.getenv("MODELS_DIR", ROOT / "models"))
        self.pipe = joblib.load(d / "fraud_pipeline.joblib")
        self.explainer = joblib.load(d / "shap_explainer.joblib")
        self.threshold = json.loads((d / "threshold.json").read_text())["threshold"]
        self.info = json.loads((d / "model_info.json").read_text())
        self.columns = self.info["input_columns"]
        self.pre = self.pipe.named_steps["pre"]
        self.model = self.pipe.named_steps["model"]
        self.model.set_params(n_jobs=1)
        scaler = self.pre.named_steps["scale"].named_transformers_["num"]
        self.mean, self.scale = scaler.mean_, scaler.scale_

    def fast_transform(self, rows):
        """sklearn preprocessing'ning numpy nusxasi (~50x tezroq)."""
        V = np.array([[r[c] for c in V_COLS] for r in rows], dtype=float)
        amount = np.array([r["Amount"] for r in rows], dtype=float)
        hour = (np.array([r["Time"] for r in rows], dtype=float) // 3600) % 24
        Z = np.column_stack([V, np.log1p(amount),
                             np.sin(2 * np.pi * hour / 24),
                             np.cos(2 * np.pi * hour / 24)])
        return (Z - self.mean) / self.scale

    def predict(self, rows, top_k=3, explain_from=None):
        """Qaytaradi [(ehtimol, sabablar)]. SHAP faqat ehtimol >= chegara bo'lsa."""
        cut = self.threshold if explain_from is None else explain_from
        Z = self.fast_transform(rows)
        proba = self.model.predict_proba(Z)[:, 1]
        out = [(float(p), []) for p in proba]
        hit = np.flatnonzero(proba >= cut)
        if len(hit):
            sv = self.explainer.shap_values(Z[hit])
            if isinstance(sv, list):
                sv = sv[1]
            sv = np.asarray(sv)
            if sv.ndim == 3:
                sv = sv[:, :, 1]
            for j, s in zip(hit, sv):
                idx = np.argsort(-np.abs(s))[:top_k]
                out[j] = (out[j][0], [{"feature": NUM_COLS[i],
                                       "impact": round(float(s[i]), 3)}
                                      for i in idx])
        return out
