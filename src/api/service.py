"""Model xizmati: yuklash, bashorat va sabablar (SHAP)."""
import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from src.config import ROOT
from src.features.build import NUM_COLS


class ModelService:
    def __init__(self, models_dir=None):
        d = Path(models_dir or os.getenv("MODELS_DIR", ROOT / "models"))
        self.pipe = joblib.load(d / "fraud_pipeline.joblib")
        self.explainer = joblib.load(d / "shap_explainer.joblib")
        self.threshold = json.loads((d / "threshold.json").read_text())["threshold"]
        self.info = json.loads((d / "model_info.json").read_text())
        self.columns = self.info["input_columns"]

    def predict(self, rows, top_k=3):
        """rows: dict'lar ro'yxati. Qaytaradi: [(ehtimol, sabablar), ...]."""
        X = pd.DataFrame(rows)[self.columns]
        proba = self.pipe.predict_proba(X)[:, 1]
        Z = self.pipe.named_steps["pre"].transform(X)
        sv = self.explainer.shap_values(Z)
        if isinstance(sv, list):
            sv = sv[1]
        sv = np.asarray(sv)
        if sv.ndim == 3:
            sv = sv[:, :, 1]
        out = []
        for p, s in zip(proba, sv):
            idx = np.argsort(-np.abs(s))[:top_k]
            reasons = [{"feature": NUM_COLS[i], "impact": round(float(s[i]), 3)}
                       for i in idx]
            out.append((float(p), reasons))
        return out
