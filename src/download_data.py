
import io
import urllib.request
import zipfile
from datetime import datetime, timezone

from src.config import DATA_RAW, DATASET_DOI, DATASET_LICENSE, DATASET_URL, DOWNLOAD_INFO, RAW_FILE


def main() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    if RAW_FILE.exists():
        print(f"Dosya zaten var: {RAW_FILE}")
        return

    print(f"İndiriliyor: {DATASET_URL}")
    with urllib.request.urlopen(DATASET_URL, timeout=60) as resp:
        payload = resp.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as zf:
        name = next(n for n in zf.namelist() if n.endswith("energydata_complete.csv"))
        RAW_FILE.write_bytes(zf.read(name))

    # indirme tarihini rapora yazabilmek için kaydediyoruz
    DOWNLOAD_INFO.write_text(
        f"source_url: {DATASET_URL}\n"
        f"doi: {DATASET_DOI}\n"
        f"license: {DATASET_LICENSE}\n"
        f"file: {RAW_FILE.name}\n"
        f"downloaded_at_utc: {datetime.now(timezone.utc).isoformat(timespec='seconds')}\n",
        encoding="utf-8",
    )
    print(f"Kaydedildi: {RAW_FILE}")


if __name__ == "__main__":
    main()
