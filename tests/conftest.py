"""CI'da og'ir kutubxonalar yo'q: ularni talab qiladigan testlar o'tkazib yuboriladi."""
from importlib.util import find_spec

collect_ignore = []
if find_spec("fastapi") is None:
    collect_ignore.append("test_api.py")
if find_spec("lightgbm") is None:
    collect_ignore.append("test_model.py")
