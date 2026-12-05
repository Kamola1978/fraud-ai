"""Ma'lumotni tekshirish (pandera) va takrorlarni olib tashlash."""
import pandera.pandas as pa

V_COLS = [f"V{i}" for i in range(1, 29)]

_cols = {"Time": pa.Column(float, pa.Check.in_range(0, 172_800)),
         "Amount": pa.Column(float, pa.Check.ge(0)),
         "Class": pa.Column(int, pa.Check.isin([0, 1]))}
_cols.update({c: pa.Column(float) for c in V_COLS})

SCHEMA = pa.DataFrameSchema(
    _cols,
    strict=True,
    checks=pa.Check(lambda df: df["Class"].nunique() == 2,
                    error="Ikkala sinf (0 va 1) bo'lishi kerak"),
)


def validate(df):
    return SCHEMA.validate(df, lazy=True)


def drop_duplicates(df):
    return df.drop_duplicates().reset_index(drop=True)
