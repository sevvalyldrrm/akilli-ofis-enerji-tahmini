"""Ham veri okuma, veri kalitesi kontrolleri ve günlük toplulaştırma.

Bu modüldeki fonksiyonlar 01_veri_kalitesi notebook'u ve sonraki adımlar tarafından
kullanılır. Tüm eşik ve yollar src.config üzerinden gelir.
"""
from __future__ import annotations

import hashlib

import pandas as pd

from src import config as C


# ---------------------------------------------------------------------------
# Okuma
# ---------------------------------------------------------------------------
def verify_raw_file() -> str:
    """Ham dosyanın SHA-256 özetini UCI orijinaliyle karşılaştırır."""
    digest = hashlib.sha256(C.RAW_FILE.read_bytes()).hexdigest()
    if digest != C.RAW_SHA256:
        raise ValueError(
            f"{C.RAW_FILE.name} UCI orijinaliyle eşleşmiyor "
            f"(beklenen {C.RAW_SHA256[:12]}…, bulunan {digest[:12]}…)."
        )
    return digest


def load_raw(verify: bool = True) -> pd.DataFrame:
    """10 dakikalık ham veriyi okur; `date` kolonunu datetime'a çevirir."""
    if verify:
        verify_raw_file()
    df = pd.read_csv(C.RAW_FILE)
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d %H:%M:%S")
    return df


# ---------------------------------------------------------------------------
# Kalite kontrolleri
# ---------------------------------------------------------------------------
def schema_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Kolon adı, veri tipi, eksik sayısı, tekil değer sayısı."""
    return pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "eksik": df.isna().sum(),
        "tekil_deger": df.nunique(),
    })


def interval_summary(df: pd.DataFrame) -> pd.Series:
    """Ardışık zaman damgaları arasındaki farkların dağılımı."""
    return df["date"].sort_values().diff().dropna().value_counts()


def missing_timestamps(df: pd.DataFrame) -> pd.DatetimeIndex:
    """İlk ve son ölçüm arasında 10 dk ızgarada bulunmayan zaman damgaları."""
    full = pd.date_range(df["date"].min(), df["date"].max(), freq=C.MEASUREMENT_FREQ)
    return full.difference(pd.DatetimeIndex(df["date"]))


def missing_by_day(df: pd.DataFrame) -> pd.DataFrame:
    """Her gün için eksik hücre sayısı (zaman bazında eksik dağılımı)."""
    return df.drop(columns="date").isna().groupby(df["date"].dt.normalize()).sum()


def range_table(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Seçilen kolonların min / çeyrekler / max değerleri."""
    return df[cols].describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.99]).T


def flat_runs(df: pd.DataFrame, min_len: int = 36) -> pd.DataFrame:
    """Aynı değerin en az `min_len` ardışık ölçüm boyunca tekrarlandığı seriler.

    36 ölçüm = 6 saat. Uzun sabit seriler takılı kalmış sensörün işareti olabilir.
    """
    rows = []
    for col in df.columns.drop("date"):
        s = df[col]
        run_id = (s != s.shift()).cumsum()
        runs = s.groupby(run_id).agg(["first", "size"])
        long = runs[runs["size"] >= min_len]
        if len(long):
            top = long.sort_values("size", ascending=False).iloc[0]
            rows.append({
                "kolon": col,
                "uzun_seri_sayisi": len(long),
                "en_uzun_seri_olcum": int(top["size"]),
                "en_uzun_seri_saat": round(top["size"] / 6, 1),
                "sabit_deger": top["first"],
            })
    return pd.DataFrame(rows).set_index("kolon") if rows else pd.DataFrame()


def physical_checks(df: pd.DataFrame) -> pd.DataFrame:
    """Fiziksel olarak şüpheli değer kuralları ve her kurala uyan kayıt sayısı."""
    indoor_t = df[C.INDOOR_TEMP_COLS]
    rh_all = df[C.INDOOR_RH_COLS + ["RH_6", "RH_out"]]
    rules = {
        "Appliances <= 0 Wh (sıfır/negatif enerji)": (df["Appliances"] <= 0),
        "lights < 0 Wh": (df["lights"] < 0),
        "Appliances > 1000 Wh / 10 dk (> 6 kW ort. güç)": (df["Appliances"] > 1000),
        "Appliances 10 Wh katı değil (çözünürlük)": (df["Appliances"] % 10 != 0),
        "İç sıcaklık 10 °C altı veya 35 °C üstü": ((indoor_t < 10) | (indoor_t > 35)).any(axis=1),
        "Dış sıcaklık (T_out) -25 °C altı veya 40 °C üstü": ((df["T_out"] < -25) | (df["T_out"] > 40)),
        "Bağıl nem 0-100 % dışında": ((rh_all < 0) | (rh_all > 100)).any(axis=1),
        "RH_6 <= 1 % (dış nem sensörü alt sınırda)": (df["RH_6"] <= 1.0),
        "RH_6 >= 99.9 % (dış nem sensörü üst sınırda)": (df["RH_6"] >= 99.9),
        "Çiy noktası > dış sıcaklık (fiziksel çelişki)": (df["Tdewpoint"] > df["T_out"] + 0.5),
        "Basınç 700-800 mmHg dışında": ((df["Press_mm_hg"] < 700) | (df["Press_mm_hg"] > 800)),
    }
    out = pd.DataFrame({
        "kayit_sayisi": {k: int(v.sum()) for k, v in rules.items()},
    })
    out["oran_%"] = (out["kayit_sayisi"] / len(df) * 100).round(2)
    return out


# ---------------------------------------------------------------------------
# Günlük toplulaştırma
# ---------------------------------------------------------------------------
def daily_coverage(df: pd.DataFrame) -> pd.DataFrame:
    """Her takvim günü için ölçüm sayısı, kapsama oranı ve geçerlilik."""
    day = df["date"].dt.normalize()
    cov = df.groupby(day).size().rename("n_obs").to_frame()
    cov.index.name = "date"
    cov["coverage"] = cov["n_obs"] / C.EXPECTED_PER_DAY
    cov["is_valid"] = cov["coverage"] >= C.MIN_COVERAGE
    return cov


def aggregate_daily(df: pd.DataFrame) -> pd.DataFrame:
    """10 dakikalık ölçümleri takvim günü bazında toplulaştırır.

    Enerji kolonları (Wh) TOPLANIR: daily_energy_kwh = sum(Appliances) / 1000.
    Hava ve iç ortam kolonları aynı günün istatistikleri olarak özetlenir; bu değerler
    t gününe aittir ve modele girerken features.py içinde bir gün geri kaydırılır.
    `rv1`, `rv2` ve takılı kalan `RH_6` toplulaştırılmaz.
    """
    d = df.copy()
    d["day"] = d["date"].dt.normalize()
    d["T_in"] = d[C.INDOOR_TEMP_COLS].mean(axis=1)    # iç ortam ortalama sıcaklığı
    d["RH_in"] = d[C.INDOOR_RH_COLS].mean(axis=1)     # iç ortam ortalama nemi
    g = d.groupby("day")

    daily = pd.DataFrame({
        "n_obs": g.size(),
        "appliances_wh": g["Appliances"].sum(),
        "lights_wh": g["lights"].sum(),
        "t_out_mean": g["T_out"].mean(),
        "t_out_min": g["T_out"].min(),
        "t_out_max": g["T_out"].max(),
        "rh_out_mean": g["RH_out"].mean(),
        "rh_out_std": g["RH_out"].std(),
        "t_in_mean": g["T_in"].mean(),
        "rh_in_mean": g["RH_in"].mean(),
        "rh_in_std": g["RH_in"].std(),
        "tdew_mean": g["Tdewpoint"].mean(),
        "wind_mean": g["Windspeed"].mean(),
        "press_mean": g["Press_mm_hg"].mean(),
        "visibility_mean": g["Visibility"].mean(),
    })
    daily.index.name = "date"
    daily["coverage"] = daily["n_obs"] / C.EXPECTED_PER_DAY
    daily["is_valid"] = daily["coverage"] >= C.MIN_COVERAGE
    # Wh -> kWh dönüşümü (1 kWh = 1000 Wh)
    daily[C.TARGET] = daily["appliances_wh"] / C.WH_PER_KWH
    daily["lights_kwh"] = daily["lights_wh"] / C.WH_PER_KWH

    first = ["n_obs", "coverage", "is_valid", C.TARGET, "appliances_wh", "lights_kwh", "lights_wh"]
    return daily[first + [c for c in daily.columns if c not in first]]


def valid_daily(daily: pd.DataFrame) -> pd.DataFrame:
    """Kapsama eşiğini geçen günler. Takvimde boşluk kalmadığını da doğrular."""
    v = daily[daily["is_valid"]].copy()
    expected = pd.date_range(v.index.min(), v.index.max(), freq="D")
    gaps = expected.difference(v.index)
    if len(gaps):
        raise ValueError(f"Geçerli günler arasında boşluk var: {list(gaps.date)}")
    return v
