"""Evidently drift hisoboti. Alohida muhitda ishlaydi (.venv-evidently, pandas < 3)."""
from evidently import DataDefinition, Dataset, Report
from evidently.presets import DataDriftPreset

from src.config import ROOT
from src.monitoring.drift import load_reference, shifted

data = load_reference()
half = len(data) // 2
ref = data.iloc[:half].reset_index(drop=True)
cur = shifted(data.iloc[half:].reset_index(drop=True))

dd = DataDefinition(numerical_columns=list(ref.columns))
snapshot = Report([DataDriftPreset()]).run(
    Dataset.from_pandas(cur, data_definition=dd),
    Dataset.from_pandas(ref, data_definition=dd))
out = ROOT / "reports" / "drift_report.html"
out.parent.mkdir(exist_ok=True)
snapshot.save_html(str(out))
print("Evidently hisoboti yozildi:", out)
