# Akıllı Ofis Enerji Planlama ve Tüketim Tahmin Sistemi

Ertesi günün cihaz elektrik tüketimini (kWh) geçmiş ölçümlerden tahmin eden ve sonuçları
tesis operasyonu açısından yorumlayan bir analiz projesi (AkademiQ ödevi).

> Sistem otomatik ekipman kontrolü yapmaz ve nihai işletme kararı vermez. Çıktı, tesis
> yöneticisinin ertesi güne hazırlanmasını destekleyen analitik bir tahmin raporudur.

**Rapor:** [`reports/rapor.md`](reports/rapor.md) (kaynak) ·
[`reports/rapor_derlenmis.md`](reports/rapor_derlenmis.md) (tablolar doldurulmuş) ·
`reports/rapor.html` (görseller gömülü, tarayıcıda açılır / yazdırılır)

## Özet sonuçlar

| | |
|---|---|
| Geçerli günlük kayıt | 136 gün (2016-01-12 → 2016-05-26) |
| Bölme | Eğitim 88 / doğrulama 21 / final test 20 gün (kronolojik) |
| Seçilen model | Ridge (α = 30), takvim + geçmiş tüketim (9 özellik) |
| Final test | MAE 3,47 kWh · RMSE 4,28 kWh · WAPE %25,4 |
| Naive baseline'a (geçen hafta aynı gün) göre | MAE −%7,8 · RMSE −%24 |
| Sızıntı testleri | 10/10 geçti (`pytest`) |

## Veri kaynağı

- **Veri seti:** Appliances Energy Prediction, UCI Machine Learning Repository
- **DOI:** [10.24432/C5VC8G](https://doi.org/10.24432/C5VC8G)
- **Lisans:** CC BY 4.0
- **Atıf:** Candanedo, L. (2017). *Appliances Energy Prediction* [Dataset]. UCI Machine Learning Repository.
- **Kullanılan dosya:** `energydata_complete.csv`
- **İndirme tarihi:** 2026-12-04 (UTC); ayrıntılar `data/raw/DOWNLOAD_INFO.txt` dosyasında
- **SHA-256:** `2820bf712ad0275cb18b85a05250926100d8e65ebb9f4d2d016ca91ea152a25d`
  (`python -m src.download_data` ve `src.data.load_raw()` dosyayı her seferinde bu özete karşı doğrular)

Ham veri GitHub'a yüklenmez. İnternet erişimi yoksa dosyayı UCI sayfasından elle indirip
`data/raw/energydata_complete.csv` olarak kaydedin.

## Kurulum ve çalıştırma

```bash
python3.13 -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements-lock.txt   # birebir sürümler (esnek: requirements.txt)
python -m src.download_data            # indirir + SHA-256 doğrular
pytest                                 # sızıntı / bölme testleri
./run_all.sh                           # 01→05 notebook'ları çalıştırır + raporu derler
```

Notebook'lar tek tek de çalıştırılabilir; sıra önemlidir (her biri bir öncekinin çıktısını okur):

| Notebook | İçerik | Rapor bölümü |
|---|---|---|
| `01_veri_kalitesi` | Kalite kontrolleri, kapsama, günlük toplama, Wh→kWh | 3–5 |
| `02_gunluk_tablo_ve_ozellikler` | Özellikler, veri sözlüğü, sızıntı testleri | 7 |
| `03_eda` | Keşifsel analiz, iş soruları 1–2 | 6 |
| `04_modelleme` | Doğrulama tasarımı, baseline'lar, Ridge/HGB araması, ablation, seçim | 8–9 |
| `05_final_test_ve_hata_analizi` | Tek seferlik final test, hata analizi, vaka incelemeleri, yorum | 10–12 |

## Klasör yapısı

```
akilli-ofis-enerji-tahmini/
├── data/
│   ├── raw/            # energydata_complete.csv, DOWNLOAD_INFO.txt (git dışı)
│   └── processed/      # daily.csv, features.csv (git dışı, yeniden üretilir)
├── notebooks/          # 01 → 05
├── reports/
│   ├── rapor.md        # proje raporu (kaynak)
│   ├── figures/        # fig01 … fig18
│   └── tables/         # notebook'ların ürettiği tablolar (CSV/JSON)
├── src/                # config, download_data, data, features, split, models, evaluate, plots, build_report
├── tests/              # test_leakage.py
├── requirements.txt / requirements-lock.txt
└── run_all.sh
```
