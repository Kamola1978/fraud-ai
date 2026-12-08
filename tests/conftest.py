"""CI'da model fayllari yo'q: model talab qiladigan testlar o'tkazib yuboriladi."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
collect_ignore = []
if not (ROOT / "models" / "model_info.json").exists():
    collect_ignore += ["test_api.py", "test_model.py"]
