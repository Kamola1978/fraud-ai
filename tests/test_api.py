"""API testlari (haqiqiy model bilan)."""
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.api.main import app, limiter, state

H = {"X-API-Key": "dev-key"}
PAYLOAD = {"Time": 0.0, "Amount": 10.0, **{f"V{i}": 0.0 for i in range(1, 29)}}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def _reset_limiter():
    limiter.reset()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["model_loaded"] is True


def test_predict_fields(client):
    r = client.post("/predict", json=PAYLOAD, headers=H)
    assert r.status_code == 200
    assert {"request_id", "probability", "decision", "threshold",
            "model_version", "reasons"} <= set(r.json())


def test_probability_range(client):
    p = client.post("/predict", json=PAYLOAD, headers=H).json()["probability"]
    assert 0.0 <= p <= 1.0


def test_decision_matches_threshold(client):
    j = client.post("/predict", json=PAYLOAD, headers=H).json()
    expected = "block" if j["probability"] >= j["threshold"] else "approve"
    assert j["decision"] == expected


def test_reasons_only_for_blocked(client):
    j = client.post("/predict", json=PAYLOAD, headers=H).json()
    assert j["decision"] == "approve" and j["reasons"] == []


def test_reasons_top3_when_explained(client):
    [(_, reasons)] = state["svc"].predict([PAYLOAD], explain_from=0.0)
    assert len(reasons) == 3


def test_fast_transform_matches_sklearn(client):
    svc = state["svc"]
    rows = [PAYLOAD, dict(PAYLOAD, Amount=250.0, Time=50_000.0, V1=1.7)]
    X = pd.DataFrame(rows)[svc.columns]
    assert np.allclose(svc.fast_transform(rows), svc.pre.transform(X))


def test_no_api_key(client):
    assert client.post("/predict", json=PAYLOAD).status_code == 401


def test_wrong_api_key(client):
    r = client.post("/predict", json=PAYLOAD, headers={"X-API-Key": "xato"})
    assert r.status_code == 401


def test_missing_field(client):
    bad = {k: v for k, v in PAYLOAD.items() if k != "V1"}
    assert client.post("/predict", json=bad, headers=H).status_code == 422


def test_extra_field_rejected(client):
    bad = dict(PAYLOAD, hacker=1)
    assert client.post("/predict", json=bad, headers=H).status_code == 422


def test_negative_amount(client):
    bad = dict(PAYLOAD, Amount=-5)
    assert client.post("/predict", json=bad, headers=H).status_code == 422


def test_batch_ok(client):
    r = client.post("/predict/batch", json={"items": [PAYLOAD] * 3}, headers=H)
    assert r.status_code == 200 and len(r.json()["predictions"]) == 3


def test_batch_empty(client):
    r = client.post("/predict/batch", json={"items": []}, headers=H)
    assert r.status_code == 422


def test_batch_too_large(client):
    r = client.post("/predict/batch", json={"items": [PAYLOAD] * 101}, headers=H)
    assert r.status_code == 422


def test_model_info_requires_key(client):
    assert client.get("/model/info").status_code == 401
    r = client.get("/model/info", headers=H)
    assert r.status_code == 200 and r.json()["version"] == "1.0.0"


def test_metrics_endpoint(client):
    r = client.get("/metrics")
    assert r.status_code == 200 and "python_info" in r.text


def test_oversized_body(client):
    r = client.post("/predict", content=b"x" * 300_000,
                    headers={**H, "Content-Type": "application/json"})
    assert r.status_code == 413


def test_rate_limit(client):
    codes = [client.post("/predict", json=PAYLOAD, headers=H).status_code
             for _ in range(61)]
    assert codes[-1] == 429
