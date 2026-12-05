"""Günlük tablodan model özelliklerini üretir.

Tahmin anı: hedef gün t için tahmin, t-1 gününün sonunda (gece yarısı) yapılır.
Bu nedenle satır t'deki her özellik yalnızca t-1 ve öncesine ait ölçümlerden türetilir.
Tek istisna takvim özellikleridir (haftanın günü, tatil): bunlar önceden bilinir.

Kurallar
- Geçmiş tüketim: önce shift(1), sonra rolling(...). Negatif kaydırma kullanılmaz.
- Hava ve lights: aynı günün günlük özeti hesaplanır, sonra shift(1) ile t-1'e kaydırılır.
- "Mükemmel hava tahmini" ek deneyi için t gününün gerçekleşen havası ayrı kolonlarda
  (`wx_t_` öneki) tutulur ve ana özellik setlerine ASLA girmez.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import config as C

Y = C.TARGET

# ---------------------------------------------------------------------------
# Özellik grupları
# ---------------------------------------------------------------------------
CALENDAR = ["dow", "is_weekend", "is_holiday"]
# `month` tabloda ve EDA'da tutulur ama modele girmez: eğitim dönemi Ocak–Nisan,
# final test tamamen Mayıs. Eğitimde hiç görülmeyen bir ay değeri modelin
# ekstrapolasyon yapmasını gerektirir (bkz. 02 notebook, bölüm 3).
EDA_ONLY = ["month"]
HISTORY = ["lag_1", "lag_7", "roll3_mean", "roll7_mean", "roll7_std", "roll7_max"]
WEATHER = [
    "t_out_mean_l1", "t_out_min_l1", "t_out_max_l1", "t_out_range_l1",
    "rh_out_mean_l1", "rh_out_std_l1",
    "t_in_mean_l1", "rh_in_mean_l1", "rh_in_std_l1",
    "temp_diff_in_out_l1", "hdd_l1",
    "wind_mean_l1", "tdew_mean_l1",
]
LIGHTS = ["lights_kwh_l1"]
# Ek deney: t gününün gerçekleşen havası (tahmin anında BİLİNMEZ)
ORACLE_WEATHER = ["wx_t_t_out_mean", "wx_t_t_out_range", "wx_t_hdd", "wx_t_rh_out_mean"]

# Ablation setleri (iş sorusu 3)
FEATURE_SETS = {
    "A_takvim_gecmis": CALENDAR + HISTORY,
    "B_A_hava": CALENDAR + HISTORY + WEATHER,
    "C_B_lights": CALENDAR + HISTORY + WEATHER + LIGHTS,
}
# Tahmin anında mevcut olan tüm özellikler
AVAILABLE_FEATURES = CALENDAR + HISTORY + WEATHER + LIGHTS


# ---------------------------------------------------------------------------
# Veri sözlüğü
# ---------------------------------------------------------------------------
_HP = "Evet: t-1 günü sonunda biliniyor"
_CAL = "Evet: takvimden önceden biliniyor"
DATA_DICTIONARY = [
    # (özellik, grup, kaynak kolon, formül, birim, tahmin anında mevcut mu)
    (Y, "Hedef", "Appliances", "Σ Appliances(t günü) / 1000", "kWh", "Hayır: tahmin edilen değer"),
    ("dow", "Takvim", "date", "t gününün haftanın günü (0=Pzt … 6=Paz)", "kategori", _CAL),
    ("is_weekend", "Takvim", "date", "1 eğer dow ∈ {5, 6}", "0/1", _CAL),
    ("month", "Takvim", "date", "t gününün ayı (1–5); modelde yok: Mayıs eğitimde görülmüyor", "kategori", _CAL),
    ("is_holiday", "Takvim", "date + Belçika 2016 tatil listesi", "1 eğer t resmi tatil", "0/1", _CAL),
    ("lag_1", "Geçmiş tüketim", "Appliances", "y(t-1)", "kWh", _HP),
    ("lag_7", "Geçmiş tüketim", "Appliances", "y(t-7)", "kWh", _HP),
    ("roll3_mean", "Geçmiş tüketim", "Appliances", "ortalama[y(t-3), y(t-2), y(t-1)]", "kWh", _HP),
    ("roll7_mean", "Geçmiş tüketim", "Appliances", "ortalama[y(t-7) … y(t-1)]", "kWh", _HP),
    ("roll7_std", "Geçmiş tüketim", "Appliances", "std[y(t-7) … y(t-1)] (n-1)", "kWh", _HP),
    ("roll7_max", "Geçmiş tüketim", "Appliances", "max[y(t-7) … y(t-1)]", "kWh", _HP),
    ("t_out_mean_l1", "Hava", "T_out", "ortalama T_out (t-1 günü)", "°C", _HP),
    ("t_out_min_l1", "Hava", "T_out", "min T_out (t-1 günü)", "°C", _HP),
    ("t_out_max_l1", "Hava", "T_out", "max T_out (t-1 günü)", "°C", _HP),
    ("t_out_range_l1", "Hava", "T_out", "max − min T_out (t-1 günü)", "°C", _HP),
    ("rh_out_mean_l1", "Hava", "RH_out", "ortalama RH_out (t-1 günü)", "%", _HP),
    ("rh_out_std_l1", "Hava", "RH_out", "std RH_out (t-1 günü), nem değişkenliği", "%", _HP),
    ("t_in_mean_l1", "Hava / iç ortam", "T1–T5, T7–T9", "8 iç sensörün ortalaması, günlük ort. (t-1)", "°C", _HP),
    ("rh_in_mean_l1", "Hava / iç ortam", "RH_1–RH_5, RH_7–RH_9", "8 iç nem sensörünün ortalaması, günlük ort. (t-1)", "%", _HP),
    ("rh_in_std_l1", "Hava / iç ortam", "RH_1–RH_5, RH_7–RH_9", "iç nem ortalamasının gün içi std'si (t-1)", "%", _HP),
    ("temp_diff_in_out_l1", "Türetilmiş (fiziksel)", "T_in, T_out", "t_in_mean − t_out_mean (t-1)", "°C", _HP),
    ("hdd_l1", "Türetilmiş (fiziksel)", "T_out", "max(0, 18 − t_out_mean) (t-1)", "°C·gün", _HP),
    ("wind_mean_l1", "Hava", "Windspeed", "ortalama rüzgâr hızı (t-1)", "m/s", _HP),
    ("tdew_mean_l1", "Hava", "Tdewpoint", "ortalama çiy noktası (t-1)", "°C", _HP),
    ("lights_kwh_l1", "Operasyon", "lights", "Σ lights(t-1 günü) / 1000", "kWh", _HP),
    ("wx_t_t_out_mean", "Ek deney (oracle)", "T_out", "ortalama T_out (t günü)", "°C", "Hayır: yalnızca mükemmel hava tahmini varsayımı"),
    ("wx_t_t_out_range", "Ek deney (oracle)", "T_out", "max − min T_out (t günü)", "°C", "Hayır: yalnızca mükemmel hava tahmini varsayımı"),
    ("wx_t_hdd", "Ek deney (oracle)", "T_out", "max(0, 18 − t_out_mean) (t günü)", "°C·gün", "Hayır: yalnızca mükemmel hava tahmini varsayımı"),
    ("wx_t_rh_out_mean", "Ek deney (oracle)", "RH_out", "ortalama RH_out (t günü)", "%", "Hayır: yalnızca mükemmel hava tahmini varsayımı"),
]


def data_dictionary() -> pd.DataFrame:
    dd = pd.DataFrame(
        DATA_DICTIONARY,
        columns=["ozellik", "grup", "kaynak_kolon", "formul", "birim", "tahmin_aninda_mevcut"],
    )

    def usage(col: str) -> str:
        if col == Y:
            return "hedef"
        if col in ORACLE_WEATHER:
            return "yalnızca ek deney"
        if col in EDA_ONLY:
            return "yalnızca EDA"
        return ", ".join(k.split("_")[0] for k, v in FEATURE_SETS.items() if col in v)

    dd["kullanildigi_set"] = dd["ozellik"].map(usage)
    return dd


# ---------------------------------------------------------------------------
# Özellik üretimi
# ---------------------------------------------------------------------------
def _same_day_weather(daily: pd.DataFrame) -> pd.DataFrame:
    """t gününün kendi hava/operasyon özeti (henüz kaydırılmamış)."""
    w = pd.DataFrame(index=daily.index)
    w["t_out_mean"] = daily["t_out_mean"]
    w["t_out_min"] = daily["t_out_min"]
    w["t_out_max"] = daily["t_out_max"]
    w["t_out_range"] = daily["t_out_max"] - daily["t_out_min"]
    w["rh_out_mean"] = daily["rh_out_mean"]
    w["rh_out_std"] = daily["rh_out_std"]
    w["t_in_mean"] = daily["t_in_mean"]
    w["rh_in_mean"] = daily["rh_in_mean"]
    w["rh_in_std"] = daily["rh_in_std"]
    w["temp_diff_in_out"] = daily["t_in_mean"] - daily["t_out_mean"]
    w["hdd"] = np.maximum(0.0, C.HDD_BASE_TEMP - daily["t_out_mean"])
    w["wind_mean"] = daily["wind_mean"]
    w["tdew_mean"] = daily["tdew_mean"]
    w["lights_kwh"] = daily["lights_kwh"]
    return w


def build_features(daily: pd.DataFrame, dropna: bool = True) -> pd.DataFrame:
    """Geçerli günlük tablodan (src.data.valid_daily çıktısı) özellik tablosu üretir.

    Girdi takvimde boşluksuz olmalıdır; aksi halde shift(1) "bir önceki gün" yerine
    "bir önceki kayıt" anlamına gelir.
    """
    expected = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
    if not daily.index.equals(expected):
        raise ValueError("Günlük tabloda takvim boşluğu var; lag özellikleri hatalı olur.")

    y = daily[Y]
    f = pd.DataFrame(index=daily.index)
    f[Y] = y

    # Takvim (t günü; önceden bilinir)
    idx = daily.index
    f["dow"] = idx.day_of_week
    f["is_weekend"] = (idx.day_of_week >= 5).astype(int)
    f["month"] = idx.month
    f["is_holiday"] = idx.isin(C.HOLIDAYS).astype(int)

    # Geçmiş tüketim: önce shift(1) -> t-1 ve öncesi
    past = y.shift(1)
    f["lag_1"] = past
    f["lag_7"] = y.shift(7)
    f["roll3_mean"] = past.rolling(3).mean()
    f["roll7_mean"] = past.rolling(7).mean()
    f["roll7_std"] = past.rolling(7).std()
    f["roll7_max"] = past.rolling(7).max()

    # Hava ve operasyon: t-1 gününe kaydır
    same_day = _same_day_weather(daily)
    lagged = same_day.shift(1).add_suffix("_l1")
    f = f.join(lagged[WEATHER + LIGHTS])

    # Ek deney: t gününün gerçekleşen havası (oracle)
    f["wx_t_t_out_mean"] = same_day["t_out_mean"]
    f["wx_t_t_out_range"] = same_day["t_out_range"]
    f["wx_t_hdd"] = same_day["hdd"]
    f["wx_t_rh_out_mean"] = same_day["rh_out_mean"]

    if dropna:
        f = f.dropna(subset=AVAILABLE_FEATURES + EDA_ONLY)
    return f
