"""Ham veriyi okuma, kalite kontrolleri ve günlük toplama."""
from __future__ import annotations

import pandas as pd

from src import config as C


def load_raw() -> pd.DataFrame:
    df = pd.read_csv(C.RAW_FILE)
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d %H:%M:%S")
    return df


# Kalite kontrolleri
def schema_summary(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "eksik": df.isna().sum(),
        "tekil_deger": df.nunique(),
    })


def interval_summary(df: pd.DataFrame) -> pd.Series:
    return df["date"].sort_values().diff().dropna().value_counts()


def missing_timestamps(df: pd.DataFrame) -> pd.DatetimeIndex:
    # ilk ve son ölçüm arasında 10 dk adımla olması gereken ama olmayan kayıtlar
    full = pd.date_range(df["date"].min(), df["date"].max(), freq=C.MEASUREMENT_FREQ)
    return full.difference(pd.DatetimeIndex(df["date"]))


def missing_by_day(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop(columns="date").isna().groupby(df["date"].dt.normalize()).sum()


def range_table(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    return df[cols].describe(percentiles=[0.01, 0.25, 0.5, 0.75, 0.99]).T


def flat_runs(df: pd.DataFrame, min_len: int = 36) -> pd.DataFrame:
    # aynı değer 6 saatten (36 ölçüm) uzun tekrar ediyorsa sensör takılmış olabilir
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
    out = pd.DataFrame({"kayit_sayisi": {k: int(v.sum()) for k, v in rules.items()}})
    out["oran_%"] = (out["kayit_sayisi"] / len(df) * 100).round(2)
    return out


# Günlük toplama
def daily_coverage(df: pd.DataFrame) -> pd.DataFrame:
    day = df["date"].dt.normalize()
    cov = df.groupby(day).size().rename("n_obs").to_frame()
    cov.index.name = "date"
    cov["coverage"] = cov["n_obs"] / C.EXPECTED_PER_DAY
    cov["is_valid"] = cov["coverage"] >= C.MIN_COVERAGE
    return cov


def aggregate_daily(df: pd.DataFrame) -> pd.DataFrame:
    # Appliances ve lights enerji (Wh) olduğu için gün içinde toplanıyor, ortalama alınmıyor.
    # Hava kolonları o günün özeti; modele girerken features.py'de 1 gün kaydırılıyor.
    d = df.copy()
    d["day"] = d["date"].dt.normalize()
    d["T_in"] = d[C.INDOOR_TEMP_COLS].mean(axis=1)
    d["RH_in"] = d[C.INDOOR_RH_COLS].mean(axis=1)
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
    # Wh -> kWh
    daily[C.TARGET] = daily["appliances_wh"] / C.WH_PER_KWH
    daily["lights_kwh"] = daily["lights_wh"] / C.WH_PER_KWH

    first = ["n_obs", "coverage", "is_valid", C.TARGET, "appliances_wh", "lights_kwh", "lights_wh"]
    return daily[first + [c for c in daily.columns if c not in first]]


def valid_daily(daily: pd.DataFrame) -> pd.DataFrame:
    # arada boşluk kalırsa shift(1) bir önceki günü değil bir önceki kaydı verir
    v = daily[daily["is_valid"]].copy()
    expected = pd.date_range(v.index.min(), v.index.max(), freq="D")
    gaps = expected.difference(v.index)
    if len(gaps):
        raise ValueError(f"Geçerli günler arasında boşluk var: {list(gaps.date)}")
    return v
