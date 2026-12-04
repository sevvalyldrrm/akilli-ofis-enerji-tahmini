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
- **İndirme tarihi:** _(veri indirildiğinde `data/raw/DOWNLOAD_INFO.txt` dosyasına otomatik yazılır)_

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
├── src/                # yeniden kullanılabilir kod
├── requirements.txt
└── README.md
```

## Kurulum ve çalıştırma

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.download_data
```

Notebook'lar `notebooks/` altında numara sırasıyla çalıştırılır.
