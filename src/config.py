"""Proje genelinde kullanılan yollar ve sabitler."""
from pathlib import Path

import pandas as pd

# --- Yollar ---------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
TABLES = REPORTS / "tables"

RAW_FILE = DATA_RAW / "energydata_complete.csv"
DOWNLOAD_INFO = DATA_RAW / "DOWNLOAD_INFO.txt"
DAILY_FILE = DATA_PROCESSED / "daily.csv"          # günlük toplulaştırılmış tablo
FEATURES_FILE = DATA_PROCESSED / "features.csv"    # model özellik tablosu

# --- Veri kaynağı ---------------------------------------------------------
DATASET_URL = (
    "https://archive.ics.uci.edu/static/public/374/appliances+energy+prediction.zip"
)
DATASET_DOI = "10.24432/C5VC8G"
DATASET_LICENSE = "CC BY 4.0"
# UCI'dan indirilen orijinal energydata_complete.csv dosyasının SHA-256 özeti.
# Yerel dosya bununla eşleşmezse analiz durdurulur (bkz. src.data.verify_raw_file).
RAW_SHA256 = "2820bf712ad0275cb18b85a05250926100d8e65ebb9f4d2d016ca91ea152a25d"

# --- Ölçüm yapısı ---------------------------------------------------------
# 10 dakikalık ölçüm -> günde 24 * 6 = 144 beklenen kayıt
MEASUREMENT_FREQ = "10min"
EXPECTED_PER_DAY = 144
# Bir günün "geçerli" sayılması için gereken minimum kapsama oranı
MIN_COVERAGE = 0.95
# Appliances ve lights kolonları: her 10 dk aralıkta tüketilen enerji (Wh)
WH_PER_KWH = 1000

TARGET = "daily_energy_kwh"

# Yazarların modele bilerek eklediği rastgele değişkenler: özellik olarak KULLANILMAZ
RANDOM_COLUMNS = ["rv1", "rv2"]

# Kolon grupları (adlar ham dosyadan doğrulanmıştır)
INDOOR_TEMP_COLS = [f"T{i}" for i in range(1, 10) if i != 6]   # T6 bina dışı (kuzey cephe)
INDOOR_RH_COLS = [f"RH_{i}" for i in range(1, 10) if i != 6]
OUTDOOR_COLS = ["T_out", "RH_out", "Press_mm_hg", "Windspeed", "Visibility", "Tdewpoint"]

# --- Takvim ---------------------------------------------------------------
# Veri Belçika'da toplanmıştır; veri dönemine (2016-01-11 → 2016-05-27) düşen
# Belçika resmi tatilleri:
HOLIDAYS = pd.to_datetime([
    "2016-03-28",  # Paskalya Pazartesisi
    "2016-05-05",  # Göğe Yükseliş
    "2016-05-16",  # Pentekost Pazartesisi
])

# Isıtma derece-gün (HDD) için baz sıcaklık (°C)
HDD_BASE_TEMP = 18.0

# --- Kronolojik bölme -----------------------------------------------------
# 129 modellenebilir günde 0.70/0.15 yuvarlama ile doğrulamayı %14,7'ye düşürüyordu;
# 0.68/0.16 -> 88 / 21 / 20 gün (%68,2 / %16,3 / %15,5), üçü de ödev aralığında.
TRAIN_FRAC = 0.68
VALID_FRAC = 0.16
# kalan ~0.16 -> final test

# Hiperparametre seçimi: eğitim+doğrulama (109 gün) üzerinde genişleyen pencereli
# TimeSeriesSplit, 5 kat × 14 gün = 70 değerlendirme günü. Final test kullanılmaz.
CV_SPLITS = 5
CV_TEST_SIZE = 14

RANDOM_STATE = 42
