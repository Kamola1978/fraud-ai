import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

V_COLS = [f"V{i}" for i in range(1, 29)]
NUM_COLS = V_COLS + ["log_amount", "hour_sin", "hour_cos"]


def add_features(X):
    X = X.copy()
    # Summa juda notekis taqsimlangan, logarifm uni tekislaydi
    X["log_amount"] = np.log1p(X["Amount"])
    # Kun soati: 23:00 va 00:00 yaqin bo'lishi uchun soatni "doira"ga joylaymiz
    hour = (X["Time"] // 3600) % 24
    X["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    X["hour_cos"] = np.cos(2 * np.pi * hour / 24)
    return X


def build_preprocessor():
    return Pipeline([
        ("features", FunctionTransformer(add_features)),
        ("scale", ColumnTransformer([("num", StandardScaler(), NUM_COLS)], remainder="drop")),
    ])
