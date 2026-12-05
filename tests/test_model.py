import json

import joblib
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import average_precision_score

MODEL_PATH = "models/fraud_pipeline.joblib"
VAL_PATH = "data/processed/val.parquet"
BASELINE_PR_AUC = 0.698


@pytest.fixture(scope="module")
def model():
    return joblib.load(MODEL_PATH)


@pytest.fixture(scope="module")
def val():
    return pd.read_parquet(VAL_PATH)


def test_probabilities_valid(model, val):
    p = model.predict_proba(val.drop(columns="Class"))[:, 1]
    assert p.shape == (len(val),)
    assert np.all((p >= 0) & (p <= 1))


def test_not_worse_than_baseline(model, val):
    p = model.predict_proba(val.drop(columns="Class"))[:, 1]
    assert average_precision_score(val["Class"], p) >= BASELINE_PR_AUC
# --- qolgan testlar ---


def test_row_order_invariance(model, val):
    # qatorlar tartibi o'zgarsa, har bir tranzaksiya bahosi o'zgarmasligi kerak
    X = val.drop(columns="Class").head(500)
    p1 = model.predict_proba(X)[:, 1]
    p2 = model.predict_proba(X.iloc[::-1])[:, 1][::-1]
    assert np.allclose(p1, p2)


def test_fraud_scores_higher_than_normal(model, val):
    # yo'naltirilgan kutish: firibgarliklarning o'rtacha ehtimoli oddiylarnikidan ancha yuqori
    p = model.predict_proba(val.drop(columns="Class"))[:, 1]
    y = val["Class"].values
    assert p[y == 1].mean() > 10 * p[y == 0].mean()


def test_threshold_file():
    with open("models/threshold.json", encoding="utf-8") as f:
        thr = json.load(f)["threshold"]
    assert 0 < thr < 1
