import json

import pandas as pd
import pandera.pandas as pa
import pytest

from src.data import ingest
from src.data.split import split_data
from src.data.validate import V_COLS, drop_duplicates, validate


def make_df(n=200):
    d = {c: [0.1 * i for i in range(n)] for c in V_COLS}
    d["Time"] = [float(i) for i in range(n)]
    d["Amount"] = [1.0 + i for i in range(n)]
    d["Class"] = [1 if i % 10 == 0 else 0 for i in range(n)]
    return pd.DataFrame(d)


def test_valid_data_passes():
    assert len(validate(make_df())) == 200


def test_negative_amount_rejected():
    df = make_df()
    df.loc[3, "Amount"] = -5.0
    with pytest.raises(pa.errors.SchemaErrors):
        validate(df)


def test_bad_class_rejected():
    df = make_df()
    df.loc[3, "Class"] = 2
    with pytest.raises(pa.errors.SchemaErrors):
        validate(df)


def test_drop_duplicates():
    df = make_df()
    assert len(drop_duplicates(pd.concat([df, df.iloc[:5]]))) == 200


def test_split_stratified_and_disjoint():
    tr, va, te = split_data(make_df(1000))
    assert len(tr) + len(va) + len(te) == 1000
    assert abs(tr["Class"].mean() - te["Class"].mean()) < 0.02
    assert not set(tr.index) & set(te.index)


def test_hash_mismatch_raises(tmp_path, monkeypatch):
    csv = tmp_path / "a.csv"
    make_df().to_csv(csv, index=False)
    monkeypatch.setattr(ingest, "HASH_PATH", tmp_path / "h.json")
    ingest.load_raw(csv)
    (tmp_path / "h.json").write_text(json.dumps({"sha256": "0" * 64}))
    with pytest.raises(ValueError):
        ingest.load_raw(csv)
