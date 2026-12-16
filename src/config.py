"""Yollar ve sabitler."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
TABLES = REPORTS / "tables"

RAW_FILE = DATA_RAW / "energydata_complete.csv"
DOWNLOAD_INFO = DATA_RAW / "DOWNLOAD_INFO.txt"
DAILY_FILE = DATA_PROCESSED / "daily.csv"
FEATURES_FILE = DATA_PROCESSED / "features.csv"

DATASET_URL = "https://archive.ics.uci.edu/static/public/374/appliances+energy+prediction.zip"
DATASET_DOI = "10.24432/C5VC8G"
DATASET_LICENSE = "CC BY 4.0"

# 10 dk'lık ölçüm -> günde 144 kayıt bekleniyor
MEASUREMENT_FREQ = "10min"
EXPECTED_PER_DAY = 144
MIN_COVERAGE = 0.95   # bundan az ölçümü olan gün atılıyor
WH_PER_KWH = 1000     # Appliances ve lights Wh cinsinden

TARGET = "daily_energy_kwh"

# rv1, rv2 veri setinde rastgele üretilmiş kolonlar, modelde kullanmıyoruz
RANDOM_COLUMNS = ["rv1", "rv2"]

# T6 / RH_6 bina dışındaki sensör, iç ortam ortalamasına katmıyoruz
INDOOR_TEMP_COLS = [f"T{i}" for i in range(1, 10) if i != 6]
INDOOR_RH_COLS = [f"RH_{i}" for i in range(1, 10) if i != 6]
OUTDOOR_COLS = ["T_out", "RH_out", "Press_mm_hg", "Windspeed", "Visibility", "Tdewpoint"]

# Belçika resmi tatilleri (veri dönemine denk gelenler)
HOLIDAYS = pd.to_datetime([
    "2016-03-28",  # Paskalya Pazartesisi
    "2016-05-05",  # Göğe Yükseliş
    "2016-05-16",  # Pentekost Pazartesisi
])

HDD_BASE_TEMP = 18.0  # ısıtma derece-gün baz sıcaklığı

# 0.70/0.15 ile 129 günde doğrulama %14,7'de kalıyordu, 0.68/0.16 -> 88/21/20 gün
TRAIN_FRAC = 0.68
VALID_FRAC = 0.16

# eğitim+doğrulama üzerinde zaman serisi CV: 5 kat x 14 gün
CV_SPLITS = 5
CV_TEST_SIZE = 14

RANDOM_STATE = 42
