"""Jonli API'ga avval normal, keyin siljigan trafik yuboradi (Prometheus alertlari demosi)."""
import argparse
import time

import requests

from src.monitoring.drift import load_reference, shifted


def send(rows, seconds, url, key, label):
    session = requests.Session()
    headers = {"X-API-Key": key}
    end, last = time.time() + seconds, time.time()
    sent = blocked = errors = 0
    while time.time() < end:
        r = session.post(url + "/predict", json=rows[sent % len(rows)], headers=headers, timeout=10)
        sent += 1
        if r.status_code == 200:
            blocked += r.json()["decision"] == "block"
        else:
            errors += 1
        if time.time() - last >= 10:
            print(f"[{label}] yuborildi={sent} bloklash={blocked / max(sent - errors, 1):.1%} xato={errors}")
            last = time.time()
    print(f"[{label}] TUGADI: {sent} so'rov, bloklash {blocked / max(sent - errors, 1):.1%}, xato {errors}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--key", default="dev-key")
    ap.add_argument("--normal-seconds", type=int, default=60)
    ap.add_argument("--shifted-seconds", type=int, default=150)
    a = ap.parse_args()
    data = load_reference()
    send(data.to_dict("records"), a.normal_seconds, a.url, a.key, "NORMAL")
    send(shifted(data).to_dict("records"), a.shifted_seconds, a.url, a.key, "SILJIGAN")


if __name__ == "__main__":
    main()
