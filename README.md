# Akıllı Ofis Enerji Planlama ve Tüketim Tahmin Sistemi

AkademiQ ödevi. Geçmiş ölçümlerden ertesi günün cihaz elektrik tüketimini (kWh) tahmin edip sonuçları
tesis yönetimi açısından yorumluyorum. Sistem ekipmanları kontrol etmiyor ve karar vermiyor, sadece
tahmin raporu üretiyor.

Rapor: [reports/rapor.md](reports/rapor.md)

## Sonuçlar kısaca

- 136 geçerli gün (12 Ocak - 26 Mayıs 2016), tarih sırasıyla 88 / 21 / 20 gün eğitim / doğrulama / test
- Seçilen model: Ridge (alpha = 30), takvim + geçmiş tüketim özellikleri
- Final test: MAE 3,47 kWh, RMSE 4,28 kWh, WAPE %25,4
- Geçen haftanın aynı gününü tahmin olarak kullanan baseline'a göre MAE %7,8, RMSE %24 daha iyi
- Sızıntı testleri: 10/10 geçti

## Veri

Appliances Energy Prediction, UCI Machine Learning Repository
([DOI 10.24432/C5VC8G](https://doi.org/10.24432/C5VC8G), CC BY 4.0).
Candanedo, L. (2017). *Appliances Energy Prediction* [Dataset]. UCI Machine Learning Repository.

Ham veri repoya eklenmedi. `python -m src.download_data` ile indirilebilir; internet yoksa UCI sayfasından
indirip `data/raw/energydata_complete.csv` olarak kaydetmek yeterli.

## Çalıştırma

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements-lock.txt
python -m src.download_data
pytest
./run_all.sh
```

Notebook'lar sırayla çalıştırılmalı, her biri bir öncekinin çıktısını kullanıyor:

1. `01_veri_kalitesi`: kalite kontrolleri, günlük toplama, Wh -> kWh
2. `02_gunluk_tablo_ve_ozellikler`: özellikler, veri sözlüğü, sızıntı testleri
3. `03_eda`: keşifsel analiz
4. `04_modelleme`: baseline'lar, Ridge ve HGB, ablation, model seçimi
5. `05_final_test_ve_hata_analizi`: final test, hata analizi, yorum

`src/` altında notebook'ların kullandığı fonksiyonlar, `reports/figures` ve `reports/tables` altında
notebook çıktıları var.
