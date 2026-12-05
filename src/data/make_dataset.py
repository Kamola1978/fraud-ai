"""Butun ma'lumot qatlamini bir buyruq bilan ishga tushiradi."""
import argparse

from src.config import PROCESSED
from src.data.ingest import load_raw
from src.data.split import save_splits, split_data
from src.data.validate import drop_duplicates, validate


def main(out_dir=PROCESSED):
    df = drop_duplicates(validate(load_raw()))
    train, val, test = split_data(df)
    save_splits(train, val, test, out_dir)
    print(f"train={len(train)} val={len(val)} test={len(test)} -> {out_dir}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(PROCESSED))
    main(ap.parse_args().out)
