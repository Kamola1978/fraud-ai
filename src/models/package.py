"""6-bosqich: modelni paketlash (artefaktlar, MLflow alias, model_info)."""
import json
import shutil
from datetime import date

import joblib
import mlflow
import pandas as pd
import shap
from mlflow import MlflowClient

from src.config import PROCESSED, ROOT

MODELS = ROOT / "models"
MODEL_NAME = "fraud_detector"
VERSION = "1.0.0"


def main():
    pipe = joblib.load(MODELS / "fraud_pipeline.joblib")
    X = pd.read_parquet(PROCESSED / "train.parquet").drop(columns=["Class"])

    ref = X.sample(5000, random_state=42).reset_index(drop=True)
    ref.to_parquet(MODELS / "reference_data.parquet")
    spec = ROOT / "src" / "features" / "feature_spec.yaml"
    shutil.copy(spec, MODELS / "feature_spec.yaml")
    explainer = shap.TreeExplainer(pipe.named_steps["model"])
    joblib.dump(explainer, MODELS / "shap_explainer.joblib")

    db = (ROOT / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(f"sqlite:///{db}")
    client = MlflowClient()
    mv = client.get_model_version_by_alias(MODEL_NAME, "staging")
    client.set_registered_model_alias(MODEL_NAME, "production", mv.version)
    client.set_model_version_tag(MODEL_NAME, mv.version, "semver", VERSION)

    thr = json.loads((MODELS / "threshold.json").read_text())
    info = {"name": MODEL_NAME, "version": VERSION,
            "mlflow_version": int(mv.version), "alias": "production",
            "packaged_at": date.today().isoformat(),
            "threshold": thr["threshold"], "input_columns": list(X.columns)}
    (MODELS / "model_info.json").write_text(json.dumps(info, indent=2))
    print("tayyor:", info["name"], info["version"], "threshold", info["threshold"])


if __name__ == "__main__":
    main()
