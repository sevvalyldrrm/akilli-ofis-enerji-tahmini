# CLAUDE.md — Akıllı Ofis Enerji Tahmini (AkademiQ ödevi)

Bu dosya projede çalışan Claude oturumları için bağlam ve kurallardır. Yanıtlar **Türkçe** olmalı.

## Amaç
UCI **Appliances Energy Prediction** (DOI 10.24432/C5VC8G, CC BY 4.0, `energydata_complete.csv`)
verisiyle **ertesi günün** enerji tüketimini (kWh) tahmin etmek ve 14 bölümlük bir rapor üretmek.
Sistem otomatik ekipman kontrolü / nihai karar önermez; sadece analitik tahmin raporu.

Değerlendirme: problem tanımı %15, veri kalitesi + günlük toplulaştırma + zaman doğrulaması %20,
özellik mühendisliği + leakage %15, baseline + model karşılaştırma + hiperparametre %20,
metrikler + hata analizi + yorum %20, rapor + operasyon + yeniden üretilebilirlik %10.
**Leakage, yanlış tarih ayrımı veya <90 günlük kayıt = proje başarısız.**

## Veri hakkında bilinenler (dosyadan doğrulanmalı)
- ~19.735 satır, 10 dk aralık, 2016-01-11 17:00 → 2016-05-27 18:00 (~137 gün).
- `Appliances` ve `lights`: her 10 dk aralıktaki enerji, **Wh**. Günlük değer = **toplam** (ortalama değil).
- `daily_energy_kwh = sum(Appliances) / 1000`. Dönüşüm raporda gösterilmeli.
- Beklenen ölçüm/gün = 144. İlk ve son gün kısmi → kapsama < `MIN_COVERAGE` (0.95) olan günler
  gerekçesiyle dışlanır, sıfırla doldurulmaz. Etkisi raporlanır.
- `rv1`, `rv2` yazarların eklediği rastgele değişkenler → model özelliği olarak KULLANILMAZ.
- Veri aslında Belçika'da bir **evden** geliyor; "ofis" senaryosu ödev kurgusu → Sınırlılıklar'da belirt.
- Tatil göstergesi: Belçika 2016 → 28 Mart (Paskalya Pzt), 5 Mayıs (Göğe Yükseliş), 16 Mayıs (Pentekost Pzt).
- Veride olmayan doluluk, çalışan sayısı vb. uydurulmaz.

## Kritik tasarım kararları
1. **Tahmin anı:** t günü, t-1 gününün sonunda tahmin edilir. Yalnızca ≤ t-1 bilgisi kullanılabilir.
2. **Hava ve `lights`:** ana modelde **t-1 günü** değerleri (sıkı senaryo). t günü gerçekleşen havası
   yalnızca "mükemmel hava tahmini" varsayımıyla ayrı bir ek deney olarak, açıkça etiketlenerek.
3. Lag/rolling özellikler: önce `shift(1)`, sonra `rolling(...)`. `shift(-1)` yasak.
   Leakage'ı kodla doğrulayan bir kontrol (assert/test) yazılmalı.
4. Ablation (iş sorusu 3): (A) takvim + geçmiş tüketim, (B) A + hava, (C) B + lights.
5. Bölme kronolojik: %68 / %16 / %16 (88/21/20 gün). Seçim: train+valid üzerinde
   TimeSeriesSplit (5×14 gün) CV MAE; hold-out tutarlılık kontrolü. Tarih aralıkları ve
   gün sayıları raporlanır. Final test **en sonda, tek sefer**.
6. Ön işleme (imputation, scaling) `sklearn.Pipeline` içinde, sadece eğitimde fit.
7. Modeller: naive baseline (`lag_1` ve `lag_7`), Ridge/ElasticNet, HistGradientBoosting veya
   RandomForest. En az bir modelde küçük, gerekçeli hiperparametre araması (yalnızca doğrulama setiyle).
   Deney tablosu: özellik seti, hiperparametreler, eğitim süresi, doğrulama MAE/RMSE.
8. Metrikler (final test): MAE, RMSE (kWh), WAPE, baseline'a göre % iyileşme, ortalama hata (yön),
   en büyük 5 mutlak hata, yüksek/düşük tüketimli gün ayrı özetleri.
9. Yorum: permutation importance veya katsayılar; 4 vaka (en yüksek, en düşük gün, en büyük + ve − hata).
   Nedensellik dili YOK ("ilişkilidir" kullan).

## Özellik grupları (her biri için veri sözlüğü: kaynak kolon, formül, birim, tahmin anında mevcut mu)
- Takvim: haftanın günü, hafta sonu, ay, tatil
- Geçmiş tüketim: lag_1, lag_7, son 3 gün ort., son 7 gün ort/std/max
- Hava/operasyon (t-1): T_out ort/min/max/aralık, nem ort/std, iç-dış sıcaklık farkı, lights toplamı,
  fiziksel gerekçeli türetilmiş değişken (örn. ısıtma derece-günü HDD = max(0, 18 - T_out_ort))

## Görseller (≥6, her birinin altında bulgu + operasyonel anlam)
zaman serisi, hedef dağılımı, hava–tüketim ilişkisi, haftanın günü karşılaştırması, günlük ölçüm
kapsaması, model hataları; ayrıca actual-vs-predicted, zaman içinde hata, hata dağılımı. → `reports/figures/`

## Proje yapısı ve iş akışı
- Kod: `src/` (config, download_data, sonraki adımlarda data/features/models modülleri)
- Notebook'lar (sırayla): `01_veri_kalitesi`, `02_gunluk_tablo_ve_ozellikler`, `03_eda`,
  `04_modelleme`, `05_final_test_ve_hata_analizi`
- Rapor sırası ödevdeki 14 başlığı izler + tesis yöneticisi için 1 sayfa özet + agent geçiş planı.
  Ek: çalıştırma talimatı, veri sözlüğü, deney tablosu, tarih aralıkları, paket sürümleri.
- Ham veri git'e girmez (`.gitignore`). Her adım sonunda anlamlı mesajla commit; push kullanıcı onayıyla.
- `RANDOM_STATE = 42`, tüm yollar `src/config.py` üzerinden.

## İlerleme
- [x] Proje iskeleti
- [x] Veri indirme + SHA-256 doğrulama (UCI ile bayt bayt aynı) + adım 0 altyapı
- [ ] GitHub (public repo: `akilli-ofis-enerji-tahmini`) — push kullanıcı onayıyla
- [x] 01 veri kalitesi (136 geçerli gün; RH_6/T6 ve rv1/rv2 modelden dışlandı)
- [x] 02 günlük tablo + özellikler + leakage testi (129 gün; month modelden çıkarıldı; 10 test)
- [x] 03 EDA (fig04–fig10)
- [x] 04 modelleme + deney tablosu (51 deney; seçim CV MAE ile: Ridge α=30, set A)
- [x] 05 final test + hata analizi + yorum (test MAE 3,47 / RMSE 4,28)
- [x] Rapor (reports/rapor.md, tablolar içine gömülü; derleyici ve SHA kontrolü sadeleştirme için kaldırıldı)
- [x] Temiz ortamda yeniden üretim (requirements-lock + run_all.sh) doğrulandı
- [ ] Kullanıcı incelemesi + commit (kullanıcı yapacak)
