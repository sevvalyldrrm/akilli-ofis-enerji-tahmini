"""Proje genelinde kullanılan yollar ve sabitler."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"

RAW_FILE = DATA_RAW / "energydata_complete.csv"
DAILY_FILE = DATA_PROCESSED / "daily.csv"

DATASET_URL = (
    "https://archive.ics.uci.edu/static/public/374/appliances+energy+prediction.zip"
)
DATASET_DOI = "10.24432/C5VC8G"

# 10 dakikalık ölçüm -> günde 24 * 6 = 144 beklenen kayıt
EXPECTED_PER_DAY = 144
# Bir günün "geçerli" sayılması için gereken minimum kapsama oranı
MIN_COVERAGE = 0.95

RANDOM_STATE = 42
