# Akıllı Ofis Enerji Planlama ve Tüketim Tahmin Sistemi

**Proje raporu: ertesi gün enerji tüketimi tahmini**
AkademiQ veri bilimi ödevi · Veri: UCI Appliances Energy Prediction (DOI 10.24432/C5VC8G)

> Bu sistem otomatik ekipman kontrolü yapmaz ve nihai işletme kararı vermez. Çıktısı, tesis yöneticisinin
> ertesi güne hazırlanmasını destekleyen analitik bir tahmin raporudur.

---

## 1. Yönetici özeti

**Amaç.** Bir binanın ertesi günkü cihaz elektrik tüketimini (kWh) bir gün önceden tahmin etmek ve bu
tahminin enerji planlamasında ne kadar güvenilir olduğunu ölçmek.

**Veri.** 10 dakikalık 19.735 gerçek ölçüm (11 Ocak – 27 Mayıs 2016), günlük toplama ile **136 geçerli gün**
(12 Ocak – 26 Mayıs 2016). Kısmi ölçümlü iki uç gün dışlandı; veri UCI'daki orijinal dosyayla bayt bayt
doğrulandı.

**Temel bulgular**

1. **Günlük tüketim büyük ölçüde günden güne değişen kullanım davranışından geliyor.** Ortalama gün
   14,0 kWh, standart sapma 4,4 kWh. Dünün tüketimi ile bugünün tüketimi arasındaki korelasyon yalnızca
   0,10. Günler arası farkı en çok yoğun cihaz kullanımı dönemlerinin sayısı belirliyor (r ≈ 0,93), ama bu
   bilgi tahmin anında mevcut değil.
2. **Haftanın günü en tutarlı sinyal.** Pazartesi, Cuma ve Cumartesi yüksek, Salı–Perşembe düşük. Hava
   değişkenleriyle ilişki zayıf. Aydınlatma tüketimi aynı gün içinde cihaz tüketimiyle ilişkili (r ≈ 0,29),
   ama bir önceki günün aydınlatması ertesi günü öngörmüyor.
3. **Seçilen model: Ridge regresyon** (haftanın günü, tatil ve 6 geçmiş tüketim özelliği). Final testte
   (20 gün) **MAE 3,47 kWh, RMSE 4,28 kWh, WAPE %25,4.**
4. **Baseline'a göre:** Ödevin naive baseline'ı "geçen haftanın aynı günü"ne göre **MAE'de %7,8, RMSE'de
   %24 daha iyi.** Ancak "son 7 gün ortalaması" gibi basit bir ortalama test döneminde MAE'de aynı düzeyde
   (3,31 kWh). Makine öğrenmesinin katma değeri **sınırlı**.
5. **Model zirve günlerini öngöremiyor:** yüksek tüketimli günlerin tamamı ortalama 8 kWh eksik, düşük
   günlerin tamamı ortalama 4 kWh fazla tahmin edildi.

**Öneri.** Model **haftalık ve dönemlik enerji bütçesi** için kullanılabilir: tam haftalarda toplam sapma
%4–9. **Günlük ekipman planı ve yüksek tüketim uyarısı için kullanılmamalı.** Zirve hazırlığı, tesis
ekibinin bildiği planlı etkinlik bilgisine dayanmalı. Bu bilginin sisteme veri olarak eklenmesi, doğruluğu
artırabilecek en önemli sonraki adım.

---

## 2. İş problemi, kullanıcı ve karar bağlamı

| | |
|---|---|
| **Kullanıcı** | Tesis/enerji operasyon ekibi ve tesis yöneticisi |
| **Karar** | Ertesi günün enerji bütçesi, klima/aydınlatma hazırlığı, yoğun gün hazırlığı, tasarruf fırsatları |
| **Tahmin anı** | t günü için tahmin, t−1 gününün sonunda (gece yarısı) üretilir |
| **Tahmin edilen** | `daily_energy_kwh`: t günündeki toplam cihaz tüketimi (kWh) |
| **Kullanılabilir bilgi** | Yalnızca t−1 ve öncesinin ölçümleri; ayrıca önceden bilinen takvim bilgisi (haftanın günü, tatil) |
| **Sistemin yapmadığı** | Otomatik ekipman kontrolü, otomatik mali karar, nihai işletme kararı |

Sistemin çıktısı, yöneticinin incelediği ve gerektiğinde göz ardı ettiği bir **karar destek** bilgisidir.
Bu nedenle tahminle birlikte bir **belirsizlik aralığı** ve tahminin **yayınlanmayacağı koşullar** da
tanımlanmıştır (bölüm 13).

**Cevaplanan iş soruları:**

| # | Soru | Cevap (bölüm) |
|---|---|---|
| 1 | Tüketim hangi dönem ve koşullarda yükseliyor? | 6 |
| 2 | Geçmiş tüketim ne kadar güçlü bir sinyal? | 6, 9 |
| 3 | Hava ve aydınlatma doğruluğu artırıyor mu? | 9 |
| 4 | ML, baseline'a göre anlamlı fayda sağlıyor mu? | 9, 10 |
| 5 | Model yüksek günlerde sistematik düşük tahmin yapıyor mu? | 11 |
| 6 | Hata planlama açısından kabul edilebilir mi? | 11 |
| 7 | Model hangi koşullarda kullanılmamalı? | 13 |

---

## 3. Veri kaynağı, lisans, zaman aralığı ve veri sözleşmesi

| Alan | Değer |
|---|---|
| Veri seti | Appliances Energy Prediction, UCI Machine Learning Repository |
| DOI | 10.24432/C5VC8G |
| Kaynak adresi | https://archive.ics.uci.edu/dataset/374/appliances+energy+prediction |
| İndirme adresi | https://archive.ics.uci.edu/static/public/374/appliances+energy+prediction.zip |
| Lisans | Creative Commons Attribution 4.0 (CC BY 4.0) |
| Atıf | Candanedo, L. (2017). *Appliances Energy Prediction* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5VC8G |
| İlgili makale | Candanedo, L. M., Feldheim, V., Deramaix, D. (2017). Data driven prediction models of energy use of appliances in a low-energy house. *Energy and Buildings*, 140, 81–97. |
| Kullanılan dosya | `energydata_complete.csv` (11.979.363 bayt) |
| İndirme tarihi | 4 Aralık 2026 (UTC) |
| Bütünlük | SHA-256 `2820bf712ad0275cb18b85a05250926100d8e65ebb9f4d2d016ca91ea152a25d`; UCI'dan yeniden indirilen dosyayla bayt bayt aynı. `src.data.load_raw()` her okumada bu özeti doğrular. |
| Zaman aralığı | 2016-01-11 17:00 → 2016-05-27 18:00, 10 dakikalık adım |
| Kayıt | 19.735 satır × 29 kolon |

**Veri sözleşmesi (kolon adları dosyadan doğrulandı):**

| Kolon | Anlam | Birim | Kullanım |
|---|---|---|---|
| `date` | Ölçüm zaman damgası | yyyy-mm-dd hh:mm:ss | indeks |
| `Appliances` | 10 dk içinde cihazların tükettiği enerji | Wh | hedefin kaynağı |
| `lights` | 10 dk içinde aydınlatmanın tükettiği enerji | Wh | operasyon özelliği |
| `T1`–`T5`, `T7`–`T9` | İç ortam oda sıcaklıkları | °C | iç sıcaklık ortalaması |
| `RH_1`–`RH_5`, `RH_7`–`RH_9` | İç ortam bağıl nemi | % | iç nem ortalaması |
| `T6`, `RH_6` | Bina dışı (kuzey cephe) sensörü | °C, % | yalnızca kalite kontrolü (`RH_6` arızalı) |
| `T_out`, `RH_out`, `Press_mm_hg`, `Windspeed`, `Visibility`, `Tdewpoint` | Chièvres hava istasyonu (saatlik, 10 dk'ya interpole) | °C, %, mmHg, m/s, km, °C | hava özellikleri |
| `rv1`, `rv2` | Yazarların eklediği rastgele değişkenler (birbirinin aynısı) | — | kullanılmaz |

**Kapsam notu.** Veri Belçika'da düşük enerjili bir **evden** toplanmıştır. Ödevdeki "akıllı ofis" senaryosu
bu veri üzerine kurulmuş bir kurgudur. Veride çalışan sayısı, doluluk, gelir veya cihaz çalışma süresi
yoktur ve bu tür değişkenler eklenmemiştir. Sonuçların bir ofise genellenmesindeki sınırlar bölüm 13'te
tartışılmıştır.

---

## 4. Veri kalite raporu

*(Kaynak: `notebooks/01_veri_kalitesi.ipynb`)*

| Kontrol | Sonuç |
|---|---|
| Boyut, kolonlar, tipler | 19.735 × 29; `date` metin → datetime, `Appliances` ve `lights` tam sayı, diğerleri ondalıklı |
| En erken / en geç | 2016-01-11 17:00 / 2016-05-27 18:00 |
| Yinelenen zaman damgası | 0 |
| 10 dk ızgarada eksik zaman damgası | 0 (tüm adımlar tam 10 dk) |
| Eksik değer (NaN) | 0: hiçbir alanda, hiçbir günde |
| Zaman bazında eksiklik | Yalnızca ilk gün (42/144 ölçüm) ve son gün (109/144) kısmi |

**Fiziksel olarak şüpheli değer kontrolleri:**

{{tablo:01_fiziksel_kontroller.csv}}

- **Enerji:** `Appliances` hiç sıfır ya da negatif değil ve 10 Wh çözünürlükte. En büyük değer 1.080 Wh / 10 dk,
  yani ortalama 6,5 kW. Birden fazla büyük cihazın aynı anda çalıştığı bir evde mümkün. En küçük değer 10 Wh,
  yani yaklaşık 60 W baz yük. **Hiçbir enerji değeri silinmedi veya kırpılmadı.**
- **Sıcaklık, basınç, çiy noktası:** Fiziksel aralık dışında değer yok; çiy noktası hiçbir ölçümde dış
  sıcaklığı aşmıyor.
- **Arızalı sensör: `RH_6`.** Dış nem sensörü kayıtların %7,4'ünde %1,0'da, %3,8'inde %99,9'da takılı kalıyor;
  en uzun takılma 58,8 saat (Şekil 1). Belçika ikliminde dış bağıl nemin %1'e inmesi fiziksel olarak mümkün
  değil. **Karar:** `RH_6` ve aynı sensör grubundaki `T6` modelde kullanılmaz; dış hava için bağımsız hava
  istasyonu kolonları (`T_out`, `RH_out`) kullanılır. `T6` ile `T_out` arasındaki korelasyon 0,975, yani
  bilgi kaybı yok.
- **Uzun sabit seriler:** `lights = 0` (aydınlatma kapalı), `Visibility` ve `Windspeed` (saatlik istasyon
  verisi, interpolasyon) için doğal. Birkaç iç sıcaklık sensöründe 6–13 saatlik sabit seriler ısıl atalet ve
  sensör çözünürlüğüyle açıklanabilir; değerler makul aralıkta.

![Şekil 1](figures/fig01_rh6_sensor_doyumu.png)

*Şekil 1 — Bulgu: Hava istasyonu nemi (`RH_out`) gün içinde %40–100 arasında yumuşak bir döngü çizerken,
`RH_6` öğle saatlerinde %1'de, gece %99,9'da düz bir çizgide kalıyor. Operasyonel anlam: Hatalı bir sensör
tahmine sessizce girerse model yanlış sinyal öğrenir. Bir sensör fiziksel olarak mümkün olmayan bir değerde
6 saatten uzun sabit kalırsa, o günün tahmini "veri kalitesi uyarısı" ile işaretlenmeli ve sensör bakım
listesine alınmalı.*

![Şekil 2](figures/fig02_sicaklik_nem_araliklari.png)

*Şekil 2 — Bulgu: İç ortam sıcaklıkları yaklaşık 15–30 °C (medyanlar 19–22 °C), dış sıcaklık −5 ile 26 °C
arasında. En yüksek iç nem banyo sensöründe (`RH_5`, en fazla %96). Operasyonel anlam: İç sıcaklık sıkı
kontrol altında; hava ile tüketim arasındaki olası ilişki dış sıcaklık ve iç–dış fark üzerinden kurulur.
Veri yaz soğutma sezonunu içermiyor.*

---

## 5. Günlük toplulaştırma ve birim dönüşümü

`Appliances`, her 10 dakikalık aralıkta tüketilen **enerjidir (Wh)**, anlık güç değildir. Bu yüzden günlük
değer ölçümlerin **toplamıdır**, ortalaması değildir:

```
daily_energy_kwh(d) = Σ Appliances_i (i ∈ d günü) / 1000        [kWh]     1 kWh = 1000 Wh
```

**Örnek (12 Ocak 2016):** 144 ölçüm, Σ Appliances = 12.340 Wh → 12.340 / 1000 = **12,34 kWh**. Fonksiyon
çıktısı aynı. İki korunum kontrolü kodda doğrulanır: günlük Wh toplamlarının toplamı ham verinin toplamına,
günlük ölçüm sayılarının toplamı satır sayısına eşittir.

**Ölçüm kapsaması.** Bir gün için beklenen ölçüm sayısı 24 × 6 = 144'tür. Kapsama = ölçüm sayısı / 144.
Geçerlilik eşiği **≥ %95** olarak belirlendi.

![Şekil 3](figures/fig03_gunluk_kapsama.png)

*Şekil 3 — Bulgu: 138 takvim gününün 136'sında kapsama %100. Yalnızca ölçümün 17:00'de başladığı
11 Ocak (%29) ve 18:00'de bittiği 27 Mayıs (%76) eşiğin altında. Operasyonel anlam: Aynı kural canlı
kullanımda da geçerli olmalı. Kapsaması %95'in altındaki bir gün hem hedef hem de ertesi günün girdisi
olarak güvenilmezdir; tahmin yayınlanmaz.*

**Karar ve etkisi.** İki kısmi gün **dışlandı**. Sıfırla doldurmak yasak; interpolasyon da uygun değil, çünkü
11 Ocak'ın eksik 17 saati farklı tüketim profiline sahip gece ve sabah saatleri. Dışlanan günler serinin
uçlarında olduğu için takvimde boşluk oluşmuyor ve lag özellikleri kesintisiz hesaplanıyor. 11 Ocak dahil
edilseydi yalnızca 7 saatlik ölçümle 5,74 kWh görünecek ve sahte bir "düşük gün" olacaktı. Dışlamayla
ortalama 13,97'den 14,03 kWh'ye değişiyor, medyan 13,26 kWh'de sabit kalıyor.

**Sonuç: günlük tabloda 136 geçerli gün (2016-01-12 → 2016-05-26)**; 90 gün şartı sağlanıyor.

---

## 6. Keşifsel analiz ve iş bulguları

*(Kaynak: `notebooks/03_eda.ipynb`. Bu bölümde model kurulmaz ve özellik seçimi yapılmaz.)*

### 6.1 Zaman serisi

![Şekil 4](figures/fig04_zaman_serisi.png)

*Şekil 4 — Bulgu: Belirgin bir trend yok; 7 günlük ortalama 11–17 kWh bandında. Asıl değişkenlik günden
güne. Ocak sonunda 5,4–10 kWh'lik düşük bir dönem var (nedeni veride yok, evin kısmen boş olduğu bir dönem
olabilir). Dört gün 24 kWh'yi aşıyor: 25 Mart, 4 Nisan, 22 Nisan, 13 Mayıs. Operasyonel anlam: Haftalık
seviye kararlı ve bütçe için öngörülebilir. Tekil zirveler ise geçmişten öngörülemiyor.*

### 6.2 Hedef dağılımı, çeyrekler ve aykırı günler

{{tablo:03_hedef_dagilimi.csv}}

![Şekil 5](figures/fig05_hedef_dagilimi.png)

*Şekil 5 — Bulgu: Medyan 13,3, ortalama 14,0 kWh, IQR 10,8–16,1 kWh, sağa çarpık (0,85). 1,5·IQR kuralına
göre 4 yüksek aykırı gün var, düşük aykırı gün yok. Aykırı günler gerçek tüketimdir ve silinmedi.
Operasyonel anlam: "Tipik gün" yaklaşık 13 kWh. Ortalama tabanlı bir bütçe yüksek günleri 10 kWh'den fazla
eksik öngörebilir; yüksek günler için ayrı bir tampon gerekir.*

### 6.3 Haftanın günü, hafta içi ve hafta sonu

{{tablo:03_haftanin_gunu.csv}}

{{tablo:03_haftaici_haftasonu.csv}}

![Şekil 6](figures/fig06_haftanin_gunu.png)

*Şekil 6 — Bulgu: Hafta sonu medyanı (14,3 kWh) hafta içinden (12,5 kWh) yüksek, ama fark istatistiksel
olarak zayıf (Mann–Whitney p = 0,11). Haftanın gününe göre desen daha belirgin: Pazartesi (ort. 16,0), Cuma
(14,9) ve Cumartesi (15,3) yüksek, Salı–Perşembe 12,6–13,0 kWh. Dört aykırı günün dördü de Pazartesi veya
Cuma. Operasyonel anlam: Haftanın günü en tutarlı takvim sinyali. Bu desen bir evin yaşam ritmini yansıtıyor;
gerçek bir ofiste hafta sonu düşüşü çok daha keskin olur.*

### 6.4 Gün içi profil

![Şekil 7](figures/fig07_gun_ici_profil.png)

*Şekil 7 — Bulgu: Gece baz yükü yaklaşık 300 W; hafta içi akşam 18:00 civarında yaklaşık 1,2 kW zirve;
hafta sonu 10:00–13:00 arası daha yüksek. Baz yük günde yaklaşık 6,1 kWh, yani günlük tüketimin ortalama
%46'sı. Operasyonel anlam: Tasarruf fırsatı iki yerde: her saat oluşan baz yük (bekleme modundaki cihazlar)
ve akşam zirvesi (kapasite ve tarife açısından en kritik dilim).*

### 6.5 Hava koşulları, aydınlatma ve tüketim

![Şekil 8](figures/fig08_hava_tuketim.png)

*Şekil 8 — Bulgu: Aynı günün dış sıcaklığıyla doğrusal ilişki yok (r = −0,01); iç sıcaklık ve dış nem için
|r| < 0,1. En ilişkili değişken aydınlatma tüketimi (r = 0,28, ρ = 0,33, p < 0,01). Aydınlatma, ölçülmeyen
doluluğun dolaylı bir göstergesi gibi davranıyor olabilir. Tahmin anında kullanılabilen t−1 sürümlerinde
ilişkiler daha da zayıf (|r| ≤ 0,06). Operasyonel anlam: Bu binada günlük cihaz tüketimi havadan çok kullanım
davranışıyla ilişkili. Veri yalnızca kış–ilkbahar dönemini kapsıyor.*

### 6.6 Geçmiş tüketimin sinyal gücü

![Şekil 9](figures/fig09_otokorelasyon.png)

*Şekil 9 — Bulgu: Otokorelasyon 1 gün gecikmede 0,10, 7 gün gecikmede 0,13; ikisi de %95 sınırının (±0,17)
içinde. Operasyonel anlam: "Dün çok tükettik, bugün de çok tüketeceğiz" varsayımı bu veride geçerli değil.*

### 6.7 Günlük farkı ne belirliyor?

![Şekil 10](figures/fig10_yuksek_yuk_donemleri.png)

*Şekil 10 — Bulgu: Gün içinde cihazların 1,8 kW'ın üzerinde çalıştığı 10 dakikalık dönemlerin sayısı,
günlük tüketimle güçlü biçimde ilişkili (r = 0,93). Her ek yoğun dönem yaklaşık 0,5 kWh ekliyor; yoğun dönem
olmayan bir gün yaklaşık 9,5 kWh'de kalıyor. Bu değişken t gününe ait olduğu için tahmin özelliği olarak
**kullanılamaz** (sızıntı olur); yalnızca açıklama amacıyla gösteriliyor. Operasyonel anlam: Yüksek günlerin
arkasında planlı cihaz kullanımı var. Tesis ekibinin önceden bildiği etkinlik/yoğun çalışma bilgisi, modelin
göremediği en güçlü sinyal olabilir.*

### 6.8 İş sorusu 1 ve 2'nin cevapları

- **Soru 1: Tüketim ne zaman ve hangi koşullarda yükseliyor?** Pazartesi, Cuma ve Cumartesi günleri; gün
  içinde akşam 17:00–20:00 arası; aydınlatma kullanımının ve yoğun cihaz kullanımı dönemlerinin fazla olduğu
  günlerde. Bu veride hava koşullarıyla belirgin bir ilişki yok. Belirgin bir mevsim trendi de yok.
- **Soru 2: Geçmiş tüketim ne kadar güçlü bir sinyal?** Zayıf. Geçmiş tüketim günden güne dalgalanmayı
  değil, yalnızca haftalık seviyeyi taşıyor. Model sonuçları bunu doğruluyor: dünün değerini kopyalayan
  naive yöntem, sabit bir ortalamadan daha kötü (bölüm 9).

---

## 7. Özellik mühendisliği

*(Kaynak: `src/features.py`, `notebooks/02_gunluk_tablo_ve_ozellikler.ipynb`)*

**Bilgi sınırı.** t satırındaki her özellik yalnızca t−1 ve öncesinin ölçümlerinden türetilir. Tek istisna,
önceden bilinen takvim bilgisidir.

```
           ... t-7   t-6   t-5   t-4   t-3   t-2   t-1  │  t  (hedef)
lag_7       ●                                            │
roll7_*     ●─────●─────●─────●─────●─────●─────●        │
roll3_mean                                ●─────●─────●  │
lag_1                                                 ●  │
hava, lights (t-1 günü özeti)                         ●  │
takvim (haftanın günü, tatil)                            │  ● önceden bilinir
                                                    tahmin anı
```

- Geçmiş tüketim: önce `shift(1)`, sonra `rolling(...)`. Pencere hiçbir zaman t gününü içermez.
- Hava ve `lights`: t−1 gününün günlük özeti (sıkı senaryo). t gününün gerçek havası yalnızca etiketli bir
  ek deneyde kullanıldı (bölüm 9.4).
- Geleceği geçmişe taşıyan negatif kaydırma hiçbir yerde yok; bu kodda otomatik olarak taranıyor.

**Özellik grupları ve kullanıldıkları setler** (tam veri sözlüğü Ek B'de):

| Grup | Özellikler | Set |
|---|---|---|
| Takvim | `dow` (haftanın günü), `is_weekend`, `is_holiday` (Belçika 2016: 28 Mart, 5 Mayıs, 16 Mayıs) | A, B, C |
| Geçmiş tüketim | `lag_1`, `lag_7`, `roll3_mean`, `roll7_mean`, `roll7_std`, `roll7_max` | A, B, C |
| Hava / iç ortam (t−1) | dış sıcaklık ort./min/maks./aralık, dış nem ort./std, iç sıcaklık ort., iç nem ort./std, rüzgâr, çiy noktası | B, C |
| Türetilmiş (fiziksel) | `temp_diff_in_out_l1`, `hdd_l1` | B, C |
| Operasyon | `lights_kwh_l1` (t−1 günü aydınlatma, kWh) | C |
| Ek deney (oracle) | t gününün gerçek havası: `wx_t_*` (4 özellik) | yalnızca ek deney |

**Fiziksel gerekçeli türetilmiş değişkenler.**
- **İç–dış sıcaklık farkı (°C):** Bina ısı kaybı yaklaşık olarak Q ≈ U·A·(T_iç − T_dış) ile orantılıdır.
  İç sıcaklık dar bantta tutulduğundan fark büyüdükçe konfor için gereken enerji artar.
- **Isıtma derece-gün, HDD = max(0, 18 − T̄_dış) (°C·gün):** Enerji sektöründe ısıtma ihtiyacının standart
  göstergesi. Ilık günlerde sıfırda kesilen doğrusal olmayan yapısıyla sıcaklık farkından ayrılır.
- `Appliances` ısıtma sisteminin değil cihazların tüketimidir. Bu değişkenlerin etkisi bu yüzden dolaylı
  olabilir ve bir hipotez olarak ablation deneyiyle test edildi.

**Kullanılmayanlar ve gerekçeleri.**
- `month`: Eğitim dönemi Ocak–Nisan, final test tamamen Mayıs. Eğitimde hiç görülmeyen bir ay değeri
  ekstrapolasyon gerektirir. Aylık ortalamalar da birbirine yakın (12,3–14,5 kWh).
- `rv1`, `rv2`: rastgele değişkenler.
- `RH_6`, `T6`: arızalı sensör grubu.

**Model tablosu:** 129 gün (2016-01-19 → 2016-05-26). İlk 7 gün, 7 günlük geçmiş penceresi için düştü.

### Sızıntı kontrolü

`tests/test_leakage.py` içindeki 10 otomatik testin hepsi geçti (`pytest` ile ya da 02 notebook'unda
çalıştırılabilir):

| Test | Kanıtladığı şey |
|---|---|
| Gelecek bozma testi (3 kesim tarihi) | t gününden itibaren **tüm** ölçümler (hedef, hava, lights) rastgele değerlerle değiştirildiğinde, t ve öncesindeki satırların tahmin anı özellikleri **hiç değişmiyor**. Testin anlamlı olduğu da kontrol ediliyor: hedef ve oracle hava gerçekten değişiyor. |
| Lag ve pencere hizalaması | `lag_1`, `lag_7`, 3 ve 7 günlük pencereler, takvimden elle seçilen t−1…t−7 günlerinden hesaplananla birebir aynı |
| Hava ve lights t−1'den | Hava, HDD ve `lights` özellikleri t−1 gününün özetine eşit |
| Hedef kopyası yok | Hiçbir özellik hedefle aynı değil; hiçbirinin korelasyonu 0,99'a ulaşmıyor |
| Negatif kaydırma taraması | `src/` ve `notebooks/` içinde negatif kaydırma yok |
| Set temizliği | A/B/C setlerinde hedef, oracle hava, `rv1/rv2`, `RH_6`, `T6` yok |
| Kronolojik bölme | Bölümler kesişmiyor, sıralı ve oranları ödev aralığında |
| Yeterli gün | Günlük tabloda ve model tablosunda ≥ 90 kayıt |

---

## 8. Zaman bazlı doğrulama tasarımı

*(Kaynak: `src/split.py`, `notebooks/04_modelleme.ipynb`)*

{{tablo:04_dogrulama_tasarimi.csv}}

Oranlar ödev aralıklarına göre %68 / %16 / %16 seçildi. %70 / %15 / %15 oranı 129 günde yuvarlama nedeniyle
doğrulamayı %14,7'ye düşürüyordu.

**Neden ek olarak genişleyen pencereli CV?** 21 günlük hold-out doğrulama seti çok küçük: tek bir aykırı
gün MAE'yi 0,3–0,4 kWh oynatabiliyor. Ön denemelerde HGB'nin doğrulama MAE'si yalnızca hiperparametreye göre
2,5 ile 3,5 kWh arasında değişti. Bu küçük set üzerinde en iyi ayarı seçmek, doğrulama gürültüsüne uyum
sağlamak olurdu. Bu yüzden hiperparametre ve model seçimi, **eğitim + doğrulama dönemi (109 gün)** üzerinde
genişleyen pencereli `TimeSeriesSplit` ile yapıldı: 5 kat × 14 gün = 70 değerlendirme günü. Hold-out
doğrulama sonuçları da her deney için raporlandı ve seçimde tutarlılık kontrolü olarak kullanıldı.

{{tablo:04_cv_katlari.csv}}

![Şekil 11](figures/fig11_dogrulama_tasarimi.png)

*Şekil 11 — Her CV katında model yalnızca o kattan önceki günlerle eğitilir ve sonraki 14 günde
değerlendirilir. Final test (gri) bu süreçte hiç kullanılmaz. Operasyonel anlam: Bu düzen, modelin canlı
kullanımda yaşayacağı durumu taklit eder: her gün yalnızca geçmişi bilerek tahmin yapmak.*

**İlkeler.**
1. Final test satırları bölmeden hemen sonra ayrıldı ve 04 notebook'unda **hiç kullanılmadı**.
2. Ön işleme (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`) sklearn `Pipeline` içinde; her katta ve
   final eğitimde yalnızca eğitim günlerinde fit edildi.
3. Yüksek ve düşük tüketimli gün eşikleri **eğitim döneminden** alındı: yüksek ≥ 16,40 kWh (Q3), düşük
   ≤ 11,09 kWh (Q1). Final testte de aynı eşikler kullanıldı.
4. Seçilen model, seçim bittikten sonra eğitim + doğrulama (109 gün) ile yeniden eğitildi ve testte
   **bir kez** çalıştırıldı.

---

## 9. Baseline ve model karşılaştırması

### 9.1 Baseline'lar

| Baseline | Tanım | CV MAE | CV RMSE | Hold-out MAE |
|---|---|---|---|---|
| naive `lag_1` | dünün tüketimi | 4,56 | 6,20 | 2,99 |
| **naive `lag_7`** | geçen haftanın aynı günü | **4,09** | **5,78** | **2,75** |
| son 7 gün ortalaması | `roll7_mean` | 3,63 | 4,86 | 3,07 |
| eğitim ortalaması | sabit | 3,39 | 4,45 | 2,94 |

Ödevin iki naive baseline'ından `lag_7` hem CV'de hem hold-out'ta daha iyi olduğu için **ana operasyonel
baseline** olarak seçildi. Ek olarak iki ortalama referansı raporlandı. Zayıf otokorelasyon nedeniyle tek bir
geçmiş günü kopyalamak, ortalamaya göre daha kötü sonuç veriyor. Bir ML modelinin gerçekten fayda
sağladığını söyleyebilmek için sabit ortalamayı da geçmesi gerekir.

### 9.2 Modeller ve hiperparametre araması

| Model | Arama alanı | Gerekçe |
|---|---|---|
| **Ridge** (düzenlileştirilmiş doğrusal) | α ∈ {1, 3, 10, 30, 100, 300, 1000} | 88 eğitim günü, zayıf sinyal: küçük α gürültüye uyar, büyük α modeli sabit ortalamaya indirger. Arama bu iki uç arasındaki davranışı gösteriyor. |
| **HistGradientBoosting** (ağaç tabanlı) | `max_depth` ∈ {2, 3}, `learning_rate` ∈ {0,03; 0,1}, `min_samples_leaf` ∈ {10, 20}; `max_iter=200`, `l2_regularization=1` | Küçük veride sığ ağaç ve büyük yaprak ezberi önler. Doğrusal olmayan ilişki var mı diye test edildi. |

Her ayar üç özellik setiyle (A, B, C) denendi. 4 baseline, 21 Ridge, 24 HGB ve 2 ek deneyle **toplam 51 deney**
yapıldı (tam tablo Ek C'de).

![Şekil 12](figures/fig12_ridge_alpha.png)

*Şekil 12 — Bulgu: CV'de MAE eğrisi U biçiminde; en iyi bölge α ≈ 10–30. Set A, B ve C'den daha iyi veya
eşit. HGB'de `min_samples_leaf = 10` sistematik olarak kötü (ezber). Hava değişkenleri eklendiğinde HGB
belirgin şekilde kötüleşiyor. Operasyonel anlam: Bu veride daha karmaşık bir model ya da daha fazla girdi
daha iyi tahmin anlamına gelmiyor. Güçlü düzenlileştirmeli, az girdili bir model hem daha kararlı hem de
daha kolay işletilebilir.*

### 9.3 Ablation: hava ve aydınlatma doğruluğu artırıyor mu? (iş sorusu 3)

{{tablo:04_ablation.csv}}

![Şekil 13](figures/fig13_ablation.png)

*Şekil 13 — Bulgu: Ridge için A → B → C geçişinde CV MAE 3,23 → 3,24 → 3,26; HGB için 3,24 → 3,57 → 3,62.
Bir önceki günün havası ve aydınlatması hatayı azaltmıyor. Operasyonel anlam: Tahmin için hava istasyonu
verisinin alınması ve bakımı gerekmiyor. Bu, canlı sistemde daha az bağımlılık ve daha az arıza noktası
demek.*

### 9.4 Ek deney: mükemmel hava tahmini (oracle)

t gününün **gerçekleşen** havası tahmin anında bilinemez. Bu deney yalnızca hava bilgisinin üst sınır değerini
ölçmek için yapıldı ve seçimde kullanılmadı. Set A modeline t gününün gerçek havası eklendiğinde **MAE
yaklaşık %5 (CV: 3,23 → 3,08) ile %10 (hold-out: 2,68 → 2,40) azaldı, RMSE ise değişmedi** (4,30 → 4,31).
Yani aynı günün havası tipik günleri biraz iyileştiriyor, büyük hataların kaynağı olan zirve günlere ise
yardımcı olmuyor.

**İş sorusu 3 — Cevap: Tahmin anında mevcut haliyle hayır.** Bir önceki günün hava değişkenleri (B) ve
aydınlatması (C) CV hatasını azaltmıyor: Ridge'de nötr ile hafif olumsuz arası, HGB'de belirgin olumsuz.
Tahmin edilen günün kendi havası küçük bir kazanç vaat ediyor; gerçek bir ertesi gün hava tahmini
entegrasyonu sonraki adımlarda test edilmeli.

### 9.5 Model seçimi

**Seçim kuralı (test görülmeden önce tanımlandı ve kodda uygulandı):**
1. Birincil ölçüt **CV MAE**. MAE, kWh cinsinden doğrudan bütçe sapması olarak okunur.
2. CV MAE farkı 0,05 kWh içindeyse daha basit ve açıklanabilir model tercih edilir (Ridge > HGB).
3. Tutarlılık: seçilen model hold-out'ta `lag_7`'den iyi olmalı.
4. Yüksek günlerdeki hata ve RMSE ayrıca değerlendirilir.

{{tablo:04_secim_karsilastirma.csv|deney,model,ozellik_seti,hiperparametreler,cv_MAE,cv_RMSE,cv_MAE_yuksek,val_MAE,cv_iyilesme_vs_lag7_%,açıklanabilirlik}}

**Seçim: Ridge (α = 30), set A, 9 özellik.** CV'de en düşük MAE (3,23), en iyi HGB ile farkı 0,01 kWh.
`lag_7`'den %21, sabit ortalamadan %5 daha iyi. Hold-out'ta da `lag_7`'den iyi. Katsayıları doğrudan
okunabiliyor, hava verisi gerektirmiyor, eğitimi milisaniyeler sürüyor. HGB RMSE'de ve yüksek günlerde biraz
daha iyi, ama açıklanabilirliği daha düşük ve hiperparametreye çok duyarlı.

---

## 10. Final test sonuçları

*(Kaynak: `notebooks/05_final_test_ve_hata_analizi.ipynb`. Test: 20 gün, 2016-05-07 → 2016-05-26.)*

{{tablo:05_test_metrikleri.csv|,MAE,RMSE,WAPE_%,ortalama_hata,MAE_iyilesme_vs_lag7_%,RMSE_iyilesme_vs_lag7_%}}

**Metrikler.** Hata = tahmin − gerçek. MAE ve RMSE kWh cinsindendir. **WAPE** = Σ|hata| / Σ gerçek × 100.
MAPE yerine WAPE seçildi: MAPE her günü kendi değerine böldüğü için düşük tüketimli günlerde yüzdeyi
şişirir; WAPE ise toplam enerji içindeki hata payını verir ve sıfıra yakın değer sorunu yaşamaz.

**Sonuçlar.**
- **Ridge: MAE 3,47 kWh, RMSE 4,28 kWh, WAPE %25,4, ortalama hata +0,69 kWh** (hafif fazla tahmin).
- **`lag_7` baseline'ına göre iyileşme: MAE %7,8, RMSE %24,3.** RMSE'deki büyük kazanç, modelin `lag_7`'nin
  yaptığı çok büyük hataları (geçen haftanın zirve gününü bu haftaya kopyalamak) yapmamasından geliyor.
- **Dürüst karşılaştırma:** Son 7 gün ortalaması (MAE 3,31) ve sabit eğitim ortalaması (3,33) test
  döneminde MAE'de Ridge'den biraz daha iyi; Ridge RMSE'de en iyisi. Farklar yaklaşık 0,15 kWh ve 20 günlük
  bir testte gürültü sınırları içinde. CV'de görülen yaklaşık %5'lik avantaj testte doğrulanmadı.

![Şekil 14](figures/fig14_gercek_tahmin.png)

*Şekil 14 — Bulgu: Gerçek tüketim 9,3–24,3 kWh arasında değişirken tahminler yalnızca 12,6–15,9 kWh arasında.
Noktalar y = x çizgisi etrafında değil, yatay bir bant üzerinde dağılıyor. Model zayıf sinyal karşısında
"güvenli" bir seviye tahmini yapıyor. **%80 tahmin aralığı** (CV artıklarından, test görülmeden):
tahmin −3,7 / +6,7 kWh, yani asimetrik. Testte günlerin yalnızca **%60'ı** aralık içinde kaldı: aralık bu
dönemde fazla dar, özellikle Mayıs'ın düşük günleri alt sınırın altına düştü.*

**İş sorusu 4 — Cevap:** ML modeli, ödevin tanımladığı naive baseline'lara göre **anlamlı fayda sağlıyor**,
özellikle büyük hataları azaltarak (RMSE −%24). Ancak bu faydanın neredeyse tamamı basit bir hareketli
ortalama ya da sabit ortalama ile de elde ediliyor. Bu veride makine öğrenmesinin katma değeri **sınırlı**.
Asıl kazanç, dünü kopyalamak yerine dalgalanmayı söndüren ve haftanın gününe göre ayarlanmış bir seviye
tahmini kullanmaktan geliyor.

---

## 11. Hata analizi ve vaka incelemeleri

### 11.1 Zaman içinde hata ve hata dağılımı

![Şekil 15](figures/fig15_zaman_icinde_hata.png)

*Şekil 15 — Bulgu: 90 günlük örneklem dışı hata (70 gün CV + 20 gün test) birlikte. Büyük eksik tahminler
tekil zirve günlerinde; 7 günlük ortalama hata ±3 kWh bandında sıfır etrafında dolaşıyor ve yön değiştiriyor.
Haftalarca süren sistematik bir sapma yok. Haftanın gününe göre ise desen var: Cuma (ort. −2,2 kWh) ve
Pazartesi (−1,2 kWh) sistematik eksik, Salı–Perşembe ve Pazar yaklaşık +1 kWh fazla tahmin ediliyor.
Operasyonel anlam: İzlemede ortalama hataya ek olarak eksik tahmin edilen zirve günlerinin sayısına
bakılmalı.*

![Şekil 16](figures/fig16_hata_dagilimi.png)

*Şekil 16 — Bulgu: Hata dağılımı sola çarpık. Küçük fazla tahminler sık (medyan hata testte +1,5 kWh),
büyük eksik tahminler seyrek ama iri (−8 ile −13 kWh). Operasyonel anlam: Risk simetrik değil; kapasite
planında tahminin üzerine tampon koymak, altına koymaktan daha önemli.*

### 11.2 En büyük beş mutlak hata

{{tablo:05_en_buyuk_5_hata.csv}}

### 11.3 Yüksek ve düşük tüketimli günler (iş sorusu 5)

{{tablo:05_segment_hata.csv}}

**İş sorusu 5 — Cevap: Evet.** Final testteki 3 yüksek günün üçü de ortalama −8,1 kWh eksik tahmin edildi.
Daha büyük örneklem olan CV döneminde de 13 yüksek günün 13'ü eksik tahmin edildi (ort. −7,9 kWh). Tersine,
düşük günlerin tamamı fazla tahmin edildi (testte +4,3 kWh). En büyük beş hatanın üçü eksik tahmin edilen
yüksek günler. Bu, düzenlileştirilmiş bir modelin zayıf sinyal karşısında beklenen "ortalamaya çekme"
davranışı. `lag_7` yüksek günlerde daha da kötü (−9,9 kWh).

### 11.4 Kabul edilebilirlik (iş sorusu 6)

{{tablo:05_haftalik_toplam.csv}}

| Kullanım | Hata | Değerlendirme |
|---|---|---|
| Tek bir günü kesin planlamak | MAE ≈ 3,5 kWh, tipik günün yaklaşık %25'i; zirvede 8 kWh'ye kadar | **Yetersiz** |
| Haftalık / dönemlik bütçe | Tam haftalarda toplam sapma %4–9; 20 günlük toplamda %+5,1 | **Kabul edilebilir** |
| Yüksek tüketim günü uyarısı | Yüksek günlerin %100'ü eksik tahmin | **Uygun değil** |

**İş sorusu 6 — Cevap:** Hata, haftalık ve dönemlik enerji bütçesi için kabul edilebilir düzeyde, çünkü
günlük hatalar birbirini kısmen götürüyor. Günlük ekipman planı veya zirve hazırlığı için kabul edilebilir
değil. Kesin eşik bir işletme kararıdır; örneğin "haftalık bütçe sapması < %10" gibi bir ölçüt ekip
tarafından tanımlanıp izlenmelidir.

### 11.5 Vaka incelemeleri

Ridge'de her tahmin, ortalama bir eğitim gününün tahmini (13,9 kWh) ile özellik katkılarının toplamına tam
olarak ayrışır: katkı = katsayı × (değer − eğitim ortalaması).

{{tablo:05_vaka_incelemeleri.csv}}

![Şekil 18](figures/fig18_vaka_incelemeleri.png)

1. **En yüksek tüketimli gün, 13 Mayıs (Cuma): gerçek 24,3, tahmin 15,9 kWh, hata −8,3 (testin en büyük
   hatası).** Model bu gün için testteki en yüksek tahmini üretti. Sebep yüksek bir geçmiş değil, tam tersi:
   önceki hafta sakin geçti (son 7 gün ort. 11,6 kWh). Negatif katsayılı `roll7_mean` ve `roll7_max` düşük
   olduğu için tahmini yukarı çekti (+1,4 ve +1,0 kWh); model "sakin haftadan sonra ortalamaya dönüş"
   bekledi. Yön doğru, ama büyüklük 8 kWh eksik.
2. **En düşük tüketimli gün, 20 Mayıs (Cuma): gerçek 9,3, tahmin 14,9 kWh, hata +5,6 (testin en büyük
   pozitif hatası).** Tahmini en çok yukarı çeken, bir hafta önceki Cuma zirvesi: `lag_7` = 24,3 kWh,
   katkısı +1,3 kWh. Aynı takvim günü bir hafta arayla 24,3 ve 9,3 kWh verebiliyor.
3. **Pozitif hata vakası, 10 Mayıs (Salı): gerçek 9,5, tahmin 14,6 kWh.** En büyük pozitif hata 20 Mayıs'tı;
   dört farklı gün incelemek için ikinci sıradaki gün seçildi. Burada da sakin geçen önceki hafta tahmini
   yukarı çekiyor (+1,2 ve +1,0 kWh); Salı etkisi (−0,4 kWh) bunu dengelemeye yetmiyor. Vaka 1 ve 3
   birlikte, "ortalamaya dönüş" ilişkisinin bazen doğru, bazen yanlış çalıştığını gösteriyor.
4. **Negatif hata vakası, 26 Mayıs (Perşembe): gerçek 21,2, tahmin 12,9 kWh, hata −8,3.** En büyük negatif
   hata 13 Mayıs'tı; ikinci sıradaki gün seçildi. Perşembe (−0,5 kWh) ve düşük geçen önceki Perşembe
   (`lag_7` = 10,1 kWh, −0,5 kWh) tahmini aşağı çekti. Model sakin bir gün beklerken tüketim zirveye çıktı;
   geçmişte bunun hiçbir öncü işareti yok.

**Ortak ders:** En büyük hatalar, geçmiş tüketim ve takvimin önceden haber vermediği günlerde oluşuyor. Bu
günleri yakalamak için modele planlı etkinlik veya yoğun kullanım planı gibi ölçülmeyen bir bilgi eklenmesi
gerekir.

---

## 12. Özellik etkisi ve model yorumu

![Şekil 17](figures/fig17_ozellik_etkisi.png)

Sayısal özellikler standartlaştırıldığı için katsayı, "özellik bir standart sapma artınca tahmin kaç kWh
değişir" anlamına gelir. Haftanın günü katsayıları ise o günün tahmine eklediği ya da çıkardığı miktardır.

**Bu veri ve model kapsamında:**
- **Haftanın günü** en büyük takvim etkisine sahip. Pazartesi tahmini yaklaşık +0,9 kWh artırıyor, Salı
  (−0,4) ve Perşembe (−0,5) azaltıyor. Bu, EDA'daki haftanın günü desenini yansıtıyor.
- **`lag_1` (+0,6) ve `lag_7` (+0,5) pozitif; `roll7_mean` (−0,7) ve `roll7_max` (−0,4) negatif.** Bu
  kombinasyon bir dengeleme ilişkisi gibi okunabilir: son günler haftalık seviyeye göre yüksekse tahmin
  artıyor; haftanın genel seviyesi ve zirvesi zaten yüksekse model ortalamaya dönüş bekliyor. Bu özellikler
  birbiriyle korelasyonlu olduğu için tek tek katsayılar dikkatli yorumlanmalı.
- **Permutation importance** (final test, 100 tekrar): `lag_1` ve `roll7_mean` en önemli. Karıştırıldıklarında
  MAE yaklaşık 0,1 kWh artıyor, ama tekrarlar arası belirsizlik de yaklaşık 0,1 kWh. `lag_7` ve `roll3_mean`
  testte ek bilgi taşımıyor.
- Tüm etkiler küçük (en büyüğü < 1 kWh). Bu, tahminlerin dar bir bantta kalmasının açıklaması.

Bu ilişkiler **nedensellik göstermez.** "Pazartesi olmak tüketimi artırır" değil, "bu veride Pazartesi günleri
daha yüksek tüketim tahminleriyle ilişkilidir" denmelidir. Aynı şekilde aydınlatma ile tüketim arasındaki
ilişki, ortak bir nedeni (evde bulunma) yansıtıyor olabilir.

---

## 13. Operasyonel öneri ve sınırlılıklar

### 13.1 Tesis yöneticisi için bir sayfalık özet

**Ertesi gün tahmini nasıl okunur?**
Her akşam ertesi gün için tek bir sayı ve bir aralık yayınlanır. Örnek:

> **Yarın (Cuma): tahmin 14,9 kWh, olası aralık 11,2 – 21,6 kWh**
> *Aralık, geçmiş performansa göre günlerin yaklaşık %80'ini kapsayacak şekilde tasarlandı. Son testte
> günlerin %60'ı aralık içinde kaldı; aralık dar kalabilir.*

Tahmin, haftanın gününe göre ayarlanmış "beklenen tipik gün"dür. Belirli bir günün zirve olup olmayacağını
söylemez.

**Beklenen hata seviyesi kWh cinsinden ne anlama geliyor?**
- Tek bir gün için tipik sapma **±3,5 kWh** (ortalama bir günün yaklaşık dörtte biri).
- Zirve günlerinde tüketim tahminin **8 kWh'ye kadar** üzerine çıkabilir. Sapma yönü asimetrik: fazla
  tahmin edildiğinde küçük miktarlarla, eksik tahmin edildiğinde büyük miktarlarla yanılıyor.
- **Haftalık toplamda** sapma tipik olarak **%4–9**. Tahmin en çok haftalık ve dönemlik bütçe için
  güvenilirdir.

**Yüksek tüketim beklenen günlerde hangi ek kontrol yapılmalı?**
Model zirve günlerini öngöremiyor. Bu yüzden "yüksek tüketim günü" kararı modelden değil, takvimden gelmeli:
1. **Pazartesi, Cuma ve Cumartesi** geçmişte zirvelerin yoğunlaştığı günler. Bu günlerde aralığın **üst
   ucu** esas alınarak bütçe ve kapasite kontrolü yapılmalı.
2. Planlı bir etkinlik, yoğun çalışma, temizlik veya bakım varsa, tahmin aralığının üst ucunun da aşılabileceği
   varsayılmalı ve ilgili sorumlu bilgilendirilmeli.
3. Ertesi gün resmi tatilse tahmin insan tarafından incelenmeli. Eğitim verisinde tatil çok az.
4. Gün sonunda gerçek tüketim aralığın üstüne çıktıysa nedeni not edilmeli. Bu notlar, modele eklenecek
   "planlı etkinlik" verisinin temelini oluşturur.

Sistem hiçbir ekipmanı otomatik açıp kapatmaz ve mali karar önermez. Tüm işlemler insan kararıdır.

**Hangi veri kalitesi koşullarında tahmin yayınlanmaz?**
- Önceki 7 günden herhangi birinin ölçüm kapsaması **%95'in altındaysa** (günde 144 beklenen ölçümün 137'sinden azı).
- Herhangi bir günde eksik zaman damgası, tekrar eden kayıt ya da sıfır/negatif enerji ölçümü varsa ve
  düzeltilmediyse.
- Bir sensör fiziksel olarak mümkün olmayan bir değerde **6 saatten uzun** sabit kaldıysa. Tahmin bu
  durumda "veri kalitesi uyarısı" ile işaretlenir; ana girdiler (`Appliances`) etkilenmişse yayınlanmaz.
- Yayınlanmayan günlerde yerine son 4 haftanın geçerli günlerinin ortalaması referans olarak gösterilir ve
  açıkça "model tahmini değil" diye etiketlenir. Bu, testte Ridge'e yakın sonuç veren sabit ortalama
  referansının (MAE 3,33 kWh) canlı karşılığıdır.

**Model hangi aralıklarla yeniden değerlendirilmeli?**
| Sıklık | Kontrol | Tetikleyici |
|---|---|---|
| Her hafta | Haftalık MAE, haftalık toplam sapma, aralık kapsaması | — |
| Her ay | Son 4 haftanın MAE'si CV düzeyiyle karşılaştırılır (3,2 kWh) | 4 haftalık MAE > 4,0 kWh **veya** aralık kapsaması 2 hafta üst üste < %70 → yeniden eğitim ve değerlendirme |
| Mevsim değişiminde | Özellikle **yaz öncesi** tam yeniden değerlendirme | Eğitim verisi Ocak–Mayıs; soğutma sezonu hiç görülmedi |
| Yapısal değişiklikte | Yeni cihaz, kullanım düzeni, kullanıcı sayısı | En az 2–3 haftalık yeni veriyle yeniden değerlendirme |

### 13.2 Model hangi koşullarda kullanılmamalı veya insan tarafından incelenmeli? (iş sorusu 7)

| Koşul | Neden | İşlem |
|---|---|---|
| Önceki 7 günde kapsaması < %95 olan gün | Lag ve pencere girdileri eksik veya yanlı | Tahmin yayınlanmaz |
| Takılı ya da fiziksel aralık dışı sensör | Veri hattı arızası işareti | Uyarı; bakım bildirimi |
| Tatil, özel etkinlik, planlı yoğun kullanım | Eğitimde neredeyse yok; model bilmiyor | İnsan incelemesi; aralığın üst ucu |
| Tüketim art arda günlerde aralık dışında | Davranış değişimi / yapısal kırılma | Yeniden değerlendirme |
| Yaz dönemi | Eğitim verisinin kapsamı dışında | Yeni veriyle yeniden eğitilmeden kullanılmaz |
| Yüksek tüketim uyarısı amacıyla | Yüksek günlerin tamamı eksik tahmin edildi | Kullanılmaz |

### 13.3 Sınırlılıklar

1. **Ev verisi, ofis senaryosu.** Veri tek bir evden geliyor. Bir ofiste hafta içi–hafta sonu farkı, gün içi
   profil ve doluluk etkisi çok farklıdır. Yöntem taşınabilir, ama sonuçlar ve katsayılar taşınamaz.
2. **Kısa ve tek mevsimli veri.** 136 gün, yalnızca Ocak–Mayıs. Yaz soğutma sezonu ve yıllık mevsimsellik
   görülmedi. `month` bu nedenle kullanılamadı.
3. **Küçük test seti.** 20 günlük final testte 0,15 kWh'lik farklar istatistiksel olarak ayırt edilemez.
   Model karşılaştırmasında 70 günlük CV daha güvenilir bir ölçüdür.
4. **Ölçülmeyen değişkenler.** Doluluk, etkinlik takvimi ve cihaz kullanım planı yok. Günlük değişkenliğin
   büyük kısmı bu bilgilerden geliyor olabilir (Şekil 10).
5. **Tatil göstergesi zayıf.** Her bölümde yalnızca bir tatil günü var; model bu değişkenden güvenilir bir etki
   öğrenemez.
6. **Tahmin aralığı kalibrasyonu.** Aralık testte %60 kapsadı (hedef %80). Daha uzun bir izleme döneminde
   yeniden kalibre edilmesi gerekir.
7. **Nedensellik yok.** Tüm ilişkiler gözlemseldir.

---

## 14. Sonuç ve sonraki adımlar

**Sonuç.** UCI Appliances Energy Prediction verisiyle, sızıntısı test edilmiş ve kronolojik olarak doğrulanmış
bir ertesi gün tüketim tahmin hattı kuruldu. Seçilen Ridge modeli final testte MAE 3,47 kWh ve RMSE 4,28 kWh
ile ödevin naive baseline'ını geçti (MAE −%7,8, RMSE −%24). Ancak basit ortalama yöntemlerine karşı
üstünlüğü sınırlı ve zirve günlerini öngöremiyor. Bu verinin en önemli dersi: günlük tüketim, geçmiş
tüketim ve havadan çok **ölçülmeyen kullanım davranışıyla** belirleniyor. Tahmin haftalık bütçe için
kullanışlı, günlük operasyon kararları için tek başına yeterli değil.

**Sonraki adımlar (öncelik sırasıyla).**
1. **Planlı etkinlik / doluluk verisi:** Tesis takviminden "yoğun gün" bilgisini modele eklemek. Şekil 10,
   kaçırılan sinyalin bu olduğunu gösteriyor.
2. **Gerçek hava tahmini entegrasyonu:** Oracle deneyi, t gününün havası bilinirse MAE'de yaklaşık %5
   kazanç olabileceğini gösterdi. Bu, gerçek bir ertesi gün hava tahminiyle test edilmeli.
3. **Daha uzun veri:** En az bir tam yıl; yaz sezonu ve mevsimsellik için.
4. **Saatlik model:** Akşam zirvesi ve kapasite planı için günlük toplam yerine saatlik profil tahmini.
5. **Aralık kalibrasyonu:** Canlı izleme verisiyle tahmin aralığının yeniden kalibre edilmesi (ör. kayan
   pencereli konformal yöntem).

---

## Son değerlendirme: Tahmin modelinden agent sistemine geçiş planı

**Hedef:** Veriyi düzenli izleyen, yeni veri geldikçe analiz yapan, anomali tespit eden, tesis yöneticisine
**gerekçeli öneriler** sunan ve **insan onayı olmadan kritik karar vermeyen** bir agent.

**Agent'ın üstleneceği görevler.**
1. Her gece verinin alınması ve kalite kontrolü: kapsama, tekrar, fiziksel aralık, takılı sensör (bölüm 4
   kuralları).
2. Ertesi gün tahmini ve aralığın üretilmesi. Sabah, bir önceki günün gerçekleşen tüketimiyle karşılaştırma.
3. Anomali tespiti: aralık dışı tüketim, gece baz yükünde artış, sensör arızası.
4. Haftalık performans raporu (MAE, haftalık sapma, aralık kapsaması) ve yeniden eğitim gerektiğinde bunun
   **önerilmesi**.
5. Yöneticiye doğal dilde, **kanıta bağlı** özet: hangi veri, hangi kural, hangi grafik.

**İnsan onayında kalacak görevler.** Ekipman, klima veya aydınlatma ayarı; bütçe ve tedarik kararı; modelin
üretime alınması veya değiştirilmesi; veri dışlama kararları; dış taraflara bildirim. Agent bunları yalnızca
öneri olarak sunar, uygulamaz.

**Veri kaynakları ve araçlar.** Sayaç ve sensör akışı (10 dk); hava istasyonu ve ertesi gün hava tahmini
servisi; tesis takvimi (etkinlik, tatil, bakım); bakım kayıtları. Araçlar: zamanlanmış veri hattı, sürümlü
model kaydı, kalite kontrol kuralları (`src/data.py`), metrik deposu, yöneticiye bildirim kanalı. Agent'ın
araçlara erişimi **salt okunur**; yazma yetkisi yalnızca kendi rapor ve öneri kayıtlarıyla sınırlı.

**Modelin agent içindeki rolü.** Model agent'ın **bir aracıdır**, karar vericisi değildir. Agent, modelin
sayısal tahminini ve aralığını alır, kalite kurallarıyla ve takvim bilgisiyle birleştirir ve gerekçesini
açıklar. Bir dil modeli bileşeni varsa yalnızca açıklama ve özetleme yapar. Sayıları kendisi üretmez,
araçlardan gelen değerleri aktarır.

**Veri kalitesi ve model performansının izlenmesi.** Günlük: kapsama, sensör kuralları, eksik/tekrar.
Haftalık: MAE, ortalama hata (yön), haftalık toplam sapma, aralık kapsaması, eksik tahmin edilen zirve sayısı.
Aylık: CV düzeyiyle karşılaştırma ve girdi dağılımı kayması (ör. sıcaklık aralığı eğitim kapsamı dışına
çıktı mı?). Eşikler bölüm 13.1'deki gibi.

**Yanlış önerilere karşı güvenlik kontrolleri.**
1. Her öneri kanıt bağlantısı taşır (veri, kural, grafik); kanıtsız öneri yayınlanmaz.
2. Öneriler yalnızca önceden tanımlı bir eylem listesinden seçilir ("kontrol et", "incele", "bilgilendir").
   Serbest biçimli eylem yok.
3. Sayısal sınır kontrolleri: tahmin fiziksel ve tarihsel aralık dışındaysa (ör. < 3 veya > 35 kWh) öneri
   bloke edilir.
4. Tüm öneri ve kararlar denetim kaydına yazılır. İnsan geri bildirimi ("doğru / yanlış / gereksiz")
   toplanır ve aylık incelenir.
5. Model sürümü değişince yeni model, eskisiyle en az 2 hafta paralel (gölge modda) çalışır.

**Agent'ın öneri üretmemesi gereken koşullar.** Veri kalitesi kuralları ihlal edildiğinde; girdiler eğitim
kapsamı dışında olduğunda (yaz sezonu, yapısal değişiklik); model performansı izleme eşiğinin altına
düştüğünde; tatil veya bilinmeyen özel gün olduğunda; araçlardan biri yanıt vermediğinde. Bu durumlarda agent
yalnızca "**öneri yok: neden ...**" bildirimi üretir.

**Prototipten üretime geçiş aşamaları.**
| Aşama | Süre | İçerik | Geçiş ölçütü |
|---|---|---|---|
| 0. Mevcut durum | — | Bu rapor: çevrimdışı model, notebook'lar | — |
| 1. Gölge mod | 4–6 hafta | Agent her gece çalışır; çıktılar yalnızca analiste gider, yöneticiye gitmez | Kalite kontrollerinin hatasız çalışması; MAE CV düzeyinde |
| 2. Danışman mod | 2–3 ay | Yöneticiye günlük özet ve öneriler; her öneri için geri bildirim | Önerilerin ≥ %80'i "yararlı"; yanlış alarm oranı kabul edilebilir |
| 3. Sınırlı üretim | Sürekli | Haftalık rapor ve anomali bildirimleri otomatik; tüm eylemler insan onaylı | Aylık performans incelemesi; yaz öncesi tam yeniden değerlendirme |
| 4. Genişleme | — | Takvim/doluluk verisi, hava tahmini, saatlik model eklenir; her ekleme gölge modda test edilir | Her yeni bileşen için aynı ölçütler |

---

## Ekler

### Ek A — Kurulum ve çalıştırma talimatı

```bash
git clone <repo-adresi> akilli-ofis-enerji-tahmini
cd akilli-ofis-enerji-tahmini
python3.13 -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements-lock.txt   # birebir sürümler (veya: requirements.txt)
python -m src.download_data            # UCI'dan indirir + SHA-256 doğrular
pytest                                 # 10 sızıntı / bölme testi
./run_all.sh                           # tüm notebook'ları sırayla çalıştırır + raporu derler
```

`run_all.sh`, notebook'ları `jupyter nbconvert --execute` ile 01 → 05 sırasıyla çalıştırır, ardından
`python -m src.build_report` ile `reports/rapor.html` dosyasını üretir. İnternet erişimi yoksa veri dosyası
UCI sayfasından elle indirilip `data/raw/energydata_complete.csv` olarak kaydedilebilir; SHA-256 kontrolü
yine yapılır.

**Klasör yapısı**

```
akilli-ofis-enerji-tahmini/
├── data/
│   ├── raw/              energydata_complete.csv, DOWNLOAD_INFO.txt   (git dışı)
│   └── processed/        daily.csv, features.csv                       (git dışı, yeniden üretilir)
├── notebooks/            01_veri_kalitesi → 05_final_test_ve_hata_analizi
├── reports/
│   ├── rapor.md          bu raporun kaynağı
│   ├── rapor.html        derlenmiş rapor (görseller gömülü)
│   ├── figures/          fig01 … fig18
│   └── tables/           notebook'ların ürettiği tüm tablolar (CSV/JSON)
├── src/                  config, download_data, data, features, split, models, evaluate, plots, build_report
├── tests/                test_leakage.py
├── requirements.txt / requirements-lock.txt
└── run_all.sh
```

### Ek B — Veri sözlüğü

{{tablo:02_veri_sozlugu.csv}}

### Ek C — Deney tablosu (51 deney)

Kolonlar: `val_*` = hold-out doğrulama (21 gün), `cv_*` = genişleyen pencereli CV (70 gün). İyileşme `lag_7`'ye
göredir. Eğitim süresi 88 günlük eğitim setinde tek fit içindir.

{{tablo:04_deney_tablosu.csv|deney,model,ozellik_seti,n_ozellik,hiperparametreler,egitim_suresi_ms,val_MAE,val_RMSE,cv_MAE,cv_MAE_std_kat,cv_RMSE,cv_MAE_yuksek,cv_iyilesme_vs_lag7_%}}

### Ek D — Tüm tarih aralıkları

| Kapsam | Başlangıç | Bitiş | Gün |
|---|---|---|---|
| Ham veri (10 dk) | 2016-01-11 17:00 | 2016-05-27 18:00 | 138 takvim günü |
| Geçerli günlük tablo | 2016-01-12 | 2016-05-26 | 136 |
| Dışlanan günler | 2016-01-11, 2016-05-27 | — | 2 |
| Model tablosu (7 günlük geçmiş sonrası) | 2016-01-19 | 2016-05-26 | 129 |
| Eğitim | 2016-01-19 | 2016-04-15 | 88 |
| Doğrulama (hold-out) | 2016-04-16 | 2016-05-06 | 21 |
| CV değerlendirme günleri (5 kat × 14) | 2016-02-27 | 2016-05-06 | 70 |
| Final eğitim (eğitim + doğrulama) | 2016-01-19 | 2016-05-06 | 109 |
| Final test | 2016-05-07 | 2016-05-26 | 20 |

### Ek E — Kullanılan paket sürümleri

{{paketler}}

### Ek F — Görsel listesi

| Şekil | Konu | Ödevdeki zorunlu tür |
|---|---|---|
| 1 | `RH_6` sensör doyumu | veri kalitesi |
| 2 | Sıcaklık/nem aralıkları | veri kalitesi |
| 3 | Günlük ölçüm kapsaması | **günlük ölçüm kapsaması** |
| 4 | Günlük tüketim zaman serisi | **zaman serisi** |
| 5 | Hedef dağılımı | **hedef dağılımı** |
| 6 | Haftanın günü | **haftanın günlerine göre karşılaştırma** |
| 7 | Gün içi profil | EDA |
| 8 | Hava–tüketim ilişkisi | **hava koşulları ile tüketim** |
| 9 | Otokorelasyon | EDA |
| 10 | Yüksek yük dönemleri | EDA |
| 11 | Doğrulama tasarımı | doğrulama |
| 12 | Ridge α eğrisi | model |
| 13 | Ablation | model |
| 14 | Gerçek–tahmin | **actual vs predicted** |
| 15 | Zaman içinde hata | **zaman içinde hata / model hataları** |
| 16 | Hata dağılımı | **hata dağılımı** |
| 17 | Özellik etkisi | yorum |
| 18 | Vaka incelemeleri | yorum |
