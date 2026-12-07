"""Prometheus metrikalari."""
from prometheus_client import Counter, Histogram

PREDICTIONS = Counter("fraud_predictions_total", "Bashoratlar soni", ["decision"])
ERRORS = Counter("fraud_errors_total", "Xato javoblar soni", ["endpoint", "code"])
LATENCY = Histogram(
    "fraud_request_seconds", "So'rov kechikishi", ["endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0),
)
PROBABILITY = Histogram(
    "fraud_probability", "Firibgarlik ehtimoli taqsimoti",
    buckets=(0.01, 0.05, 0.1, 0.28, 0.5, 0.8, 0.95, 1.0),
)
AMOUNT = Histogram(
    "fraud_amount", "Tranzaksiya summasi (drift uchun)",
    buckets=(1, 5, 10, 25, 50, 100, 250, 500, 1000, 5000),
)
