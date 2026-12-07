"""Locust yuklama testi: /predict ga ko'p foydalanuvchi."""
import random

from locust import HttpUser, between, task

H = {"X-API-Key": "dev-key"}


def make_tx():
    tx = {"Time": random.uniform(0, 172_000),
          "Amount": round(min(random.expovariate(1 / 80), 5000), 2)}
    tx.update({f"V{i}": random.gauss(0, 1.5) for i in range(1, 29)})
    return tx


class FraudUser(HttpUser):
    wait_time = between(1, 3)

    @task(10)
    def predict(self):
        self.client.post("/predict", json=make_tx(), headers=H, name="/predict")

    @task(1)
    def health(self):
        self.client.get("/health", name="/health")
