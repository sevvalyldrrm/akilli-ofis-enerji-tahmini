"""UCI Appliances Energy Prediction veri setini indirir, doğrular ve indirme bilgisini kaydeder.

Kullanım:  python -m src.download_data
"""
import hashlib
import io
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from src.config import (
    DATA_RAW,
    DATASET_DOI,
    DATASET_LICENSE,
    DATASET_URL,
    DOWNLOAD_INFO,
    RAW_FILE,
    RAW_SHA256,
)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    if RAW_FILE.exists():
        print(f"Zaten mevcut: {RAW_FILE}")
    else:
        print(f"İndiriliyor: {DATASET_URL}")
        with urllib.request.urlopen(DATASET_URL, timeout=60) as resp:
            payload = resp.read()
        with zipfile.ZipFile(io.BytesIO(payload)) as zf:
            name = next(n for n in zf.namelist() if n.endswith("energydata_complete.csv"))
            RAW_FILE.write_bytes(zf.read(name))
        DOWNLOAD_INFO.write_text(
            f"source_url: {DATASET_URL}\n"
            f"doi: {DATASET_DOI}\n"
            f"license: {DATASET_LICENSE}\n"
            f"file: {RAW_FILE.name}\n"
            f"downloaded_at_utc: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n",
            encoding="utf-8",
        )
        print(f"Kaydedildi: {RAW_FILE} ({RAW_FILE.stat().st_size:,} bayt)")

    digest = sha256_of(RAW_FILE)
    if digest != RAW_SHA256:
        raise SystemExit(
            f"SHA-256 uyuşmuyor!\n  beklenen: {RAW_SHA256}\n  bulunan:  {digest}\n"
            "Dosya UCI'daki orijinal dosya değil; silip yeniden indirin."
        )
    print(f"SHA-256 doğrulandı: {digest}")


if __name__ == "__main__":
    main()
