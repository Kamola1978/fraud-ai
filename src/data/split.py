"""Stratifikatsiyalangan bo'lish: train 70 / val 15 / test 15."""
from pathlib import Path

from sklearn.model_selection import train_test_split

from src.config import PROCESSED

SEED = 42


def split_data(df, seed=SEED):
    train, rest = train_test_split(
        df, test_size=0.30, stratify=df["Class"], random_state=seed)
    val, test = train_test_split(
        rest, test_size=0.50, stratify=rest["Class"], random_state=seed)
    return train, val, test


def save_splits(train, val, test, out_dir=PROCESSED):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, part in [("train", train), ("val", val), ("test", test)]:
        part.to_parquet(out / f"{name}.parquet")
