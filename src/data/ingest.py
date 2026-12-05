"""Xom ma'lumotni o'qish va yaxlitligini tekshirish."""
import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd

from src.config import RAW

RAW_PATH = RAW / "creditcard.csv"
HASH_PATH = RAW / "creditcard.sha256.json"
SOURCE = "Kaggle: mlg-ulb/creditcardfraud"


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def meta(path, digest):
    return {"file": path.name, "sha256": digest, "source": SOURCE,
            "loaded_at": date.today().isoformat()}


def load_raw(path: Path = RAW_PATH) -> pd.DataFrame:
    """CSV ni o'qiydi; birinchi marta hash saqlaydi, keyin solishtiradi."""
    digest = sha256_of(path)
    if HASH_PATH.exists():
        saved = json.loads(HASH_PATH.read_text())["sha256"]
        if saved != digest:
            raise ValueError("Fayl o'zgargan! SHA-256 mos kelmadi.")
    else:
        HASH_PATH.write_text(json.dumps(meta(path, digest), indent=2))
    return pd.read_csv(path)
