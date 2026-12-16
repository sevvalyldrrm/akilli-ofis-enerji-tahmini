#!/usr/bin/env bash
# Tüm analizi baştan çalıştırır (önce: source .venv/bin/activate)
set -e
cd "$(dirname "$0")"

python -m src.download_data
python -m pytest -q
for nb in notebooks/0*.ipynb; do
  echo "Çalıştırılıyor: $nb"
  jupyter nbconvert --to notebook --execute --inplace "$nb"
done
echo "Bitti. Şekiller reports/figures, tablolar reports/tables altında."
