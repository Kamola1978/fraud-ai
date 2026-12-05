"""Loyiha yo'llari: qayerdan ishga tushirilishidan qat'i nazar bir xil."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
