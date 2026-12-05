#!/usr/bin/env bash
# Tüm analizi baştan üretir: veri doğrulama -> testler -> notebook'lar (01→05) -> rapor.
set -euo pipefail
cd "$(dirname "$0")"
PY="$(command -v "${PYTHON:-python}")"
case "$PY" in /*) ;; *) PY="$PWD/$PY" ;; esac   # notebooks/ içine geçince de bulunsun

"$PY" -m src.download_data
"$PY" -m pytest -q
for nb in notebooks/0*.ipynb; do
  echo ">> $nb"
  (cd notebooks && "$PY" -m jupyter nbconvert --to notebook --execute --inplace "$(basename "$nb")")
done
"$PY" -m pytest -q        # notebook'lar çalıştıktan sonra statik taramayı tekrarla
"$PY" -m src.build_report
echo "Tamamlandı: reports/rapor.html"
