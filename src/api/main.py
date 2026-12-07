"""FastAPI xizmati: kredit karta firibgarligini aniqlash."""
import os
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request, Response
from fastapi.responses import JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from src.api import metrics as m
from src.api.schemas import BatchRequest, BatchResponse, Prediction, Transaction
from src.api.security import check_api_key
from src.api.service import ModelService

MAX_BODY = 200_000  # bayt
WARMUP = {"Time": 0.0, "Amount": 1.0, **{f"V{i}": 0.0 for i in range(1, 29)}}
AUTH = Depends(check_api_key)
limiter = Limiter(key_func=get_remote_address,
                  enabled=os.getenv("RATE_LIMIT", "on") == "on")
state = {}


@asynccontextmanager
async def lifespan(app):
    state["svc"] = ModelService()
    state["svc"].predict([WARMUP], explain_from=0.0)  # isitish
    yield
    state.clear()


app = FastAPI(title="Fraud Detection API", version="1.0.0", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.middleware("http")
async def guard(request: Request, call_next):
    if int(request.headers.get("content-length", 0)) > MAX_BODY:
        return JSONResponse({"detail": "So'rov juda katta"}, status_code=413)
    response = await call_next(request)
    if response.status_code >= 400:
        m.ERRORS.labels(request.url.path, str(response.status_code)).inc()
    return response


def make_prediction(svc, proba, reasons):
    decision = "block" if proba >= svc.threshold else "approve"
    m.PREDICTIONS.labels(decision).inc()
    m.PROBABILITY.observe(proba)
    return Prediction(
        request_id=uuid.uuid4().hex, probability=round(proba, 6),
        decision=decision, threshold=svc.threshold,
        model_version=svc.info["version"], reasons=reasons)


@app.post("/predict", response_model=Prediction)
@limiter.limit("60/minute")
def predict(request: Request, tx: Transaction, _=AUTH):
    t0 = time.perf_counter()
    svc = state["svc"]
    [(proba, reasons)] = svc.predict([tx.model_dump()])
    m.AMOUNT.observe(tx.Amount)
    result = make_prediction(svc, proba, reasons)
    m.LATENCY.labels("/predict").observe(time.perf_counter() - t0)
    return result


@app.post("/predict/batch", response_model=BatchResponse)
@limiter.limit("10/minute")
def predict_batch(request: Request, body: BatchRequest, _=AUTH):
    t0 = time.perf_counter()
    svc = state["svc"]
    results = svc.predict([t.model_dump() for t in body.items])
    for t in body.items:
        m.AMOUNT.observe(t.Amount)
    preds = [make_prediction(svc, p, r) for p, r in results]
    m.LATENCY.labels("/predict/batch").observe(time.perf_counter() - t0)
    return BatchResponse(predictions=preds)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": "svc" in state}


@app.get("/model/info")
def model_info(_=AUTH):
    svc = state["svc"]
    return {**svc.info, "threshold": svc.threshold}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
