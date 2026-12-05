# Akıllı Ofis Enerji Planlama ve Tüketim Tahmin Sistemi

Ertesi günün elektrik tüketimini (kWh) geçmiş ölçümlerden tahmin eden ve sonuçları
tesis operasyonu açısından yorumlayan bir analiz projesi (AkademiQ ödevi).

> Sistem otomatik ekipman kontrolü yapmaz ve nihai işletme kararı vermez. Çıktı, tesis
> yöneticisinin ertesi güne hazırlanmasını destekleyen analitik bir tahmin raporudur.

## Veri kaynağı

- **Veri seti:** Appliances Energy Prediction — UCI Machine Learning Repository
- **DOI:** [10.24432/C5VC8G](https://doi.org/10.24432/C5VC8G)
- **Lisans:** CC BY 4.0
- **Atıf:** Candanedo, L. (2017). *Appliances Energy Prediction* [Dataset]. UCI Machine Learning Repository.
- **Kullanılan dosya:** `energydata_complete.csv`
- **İndirme tarihi:** 2026-12-04 (UTC) — ayrıntı `data/raw/DOWNLOAD_INFO.txt`
- **SHA-256:** `2820bf712ad0275cb18b85a05250926100d8e65ebb9f4d2d016ca91ea152a25d`
  (`python -m src.download_data` her çalıştığında dosyayı bu özete karşı doğrular)

Ham veri GitHub'a yüklenmez. İndirmek için:

```bash
python -m src.download_data
```

İnternet erişimi yoksa dosyayı UCI sayfasından elle indirip `data/raw/energydata_complete.csv` olarak kaydedin.

## Klasör yapısı

```
akilli-ofis-enerji-tahmini/
├── data/
│   ├── raw/            # energydata_complete.csv (git dışı)
│   └── processed/      # günlük tablo (git dışı, yeniden üretilebilir)
├── notebooks/          # analiz notebook'ları (sırayla çalıştırılır)
├── reports/
│   └── figures/        # rapor görselleri
├── reports/tables/     # deney ve metrik tabloları
├── src/                # yeniden kullanılabilir kod
├── tests/              # sızıntı ve bölme testleri
├── requirements.txt
└── README.md
```

## Kurulum ve çalıştırma

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt      # birebir sürümler için: requirements-lock.txt
python -m src.download_data         # indirir + SHA-256 doğrular
pytest                              # sızıntı / bölme testleri
```

Notebook'lar `notebooks/` altında numara sırasıyla çalıştırılır.
