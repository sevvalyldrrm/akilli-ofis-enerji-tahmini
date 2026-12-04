"""UCI Appliances Energy Prediction veri setini indirir ve indirme bilgisini kaydeder.

Kullanım:  python -m src.download_data
"""
import io
import urllib.request
import zipfile
from datetime import datetime, timezone

from src.config import DATA_RAW, DATASET_DOI, DATASET_URL, RAW_FILE


def main() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    if RAW_FILE.exists():
        print(f"Zaten mevcut: {RAW_FILE}")
        return

    print(f"İndiriliyor: {DATASET_URL}")
    with urllib.request.urlopen(DATASET_URL, timeout=60) as resp:
        payload = resp.read()

    with zipfile.ZipFile(io.BytesIO(payload)) as zf:
        name = next(n for n in zf.namelist() if n.endswith("energydata_complete.csv"))
        RAW_FILE.write_bytes(zf.read(name))

    info = DATA_RAW / "DOWNLOAD_INFO.txt"
    info.write_text(
        f"source_url: {DATASET_URL}\n"
        f"doi: {DATASET_DOI}\n"
        f"license: CC BY 4.0\n"
        f"file: {RAW_FILE.name}\n"
        f"downloaded_at_utc: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n",
        encoding="utf-8",
    )
    print(f"Kaydedildi: {RAW_FILE} ({RAW_FILE.stat().st_size:,} bayt)")


if __name__ == "__main__":
    main()
