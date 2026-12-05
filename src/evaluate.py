"""Hata metrikleri ve hata özetleri.

Hata tanımı: hata = tahmin − gerçek.
  hata > 0 -> model fazla tahmin etti (yüksek tahmin)
  hata < 0 -> model eksik tahmin etti (düşük tahmin)
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def mae(y, p) -> float:
    return float(np.mean(np.abs(np.asarray(p) - np.asarray(y))))


def rmse(y, p) -> float:
    return float(np.sqrt(np.mean((np.asarray(p) - np.asarray(y)) ** 2)))


def wape(y, p) -> float:
    """Ağırlıklı mutlak yüzde hata: Σ|hata| / Σ|gerçek| × 100.

    MAPE'nin aksine her günü kendi değerine bölmez; düşük tüketimli günlerde
    yüzdenin patlaması sorunu yoktur ve toplam enerji içindeki hata payı olarak okunur.
    """
    y = np.asarray(y)
    return float(np.sum(np.abs(np.asarray(p) - y)) / np.sum(np.abs(y)) * 100)


def bias(y, p) -> float:
    """Ortalama hata (tahmin − gerçek). Pozitif: sistematik fazla tahmin."""
    return float(np.mean(np.asarray(p) - np.asarray(y)))


def improvement(model_err: float, baseline_err: float) -> float:
    """Baseline'a göre yüzde iyileşme (pozitif = model daha iyi)."""
    return float((baseline_err - model_err) / baseline_err * 100)


def metrics(y, p, high_thr: float | None = None, low_thr: float | None = None) -> dict:
    y = np.asarray(y, dtype=float)
    p = np.asarray(p, dtype=float)
    out = {
        "MAE": mae(y, p),
        "RMSE": rmse(y, p),
        "WAPE_%": wape(y, p),
        "ortalama_hata": bias(y, p),
    }
    if high_thr is not None:
        hi = y >= high_thr
        out["MAE_yuksek_gun"] = mae(y[hi], p[hi]) if hi.any() else np.nan
        out["hata_yuksek_gun"] = bias(y[hi], p[hi]) if hi.any() else np.nan
        out["n_yuksek_gun"] = int(hi.sum())
    if low_thr is not None:
        lo = y <= low_thr
        out["MAE_dusuk_gun"] = mae(y[lo], p[lo]) if lo.any() else np.nan
        out["hata_dusuk_gun"] = bias(y[lo], p[lo]) if lo.any() else np.nan
        out["n_dusuk_gun"] = int(lo.sum())
    return out


def segment_summary(y: pd.Series, p: pd.Series, high_thr: float, low_thr: float) -> pd.DataFrame:
    """Yüksek / normal / düşük tüketimli günler için ayrı hata özeti."""
    seg = pd.Series(np.where(y >= high_thr, "yüksek", np.where(y <= low_thr, "düşük", "normal")),
                    index=y.index)
    rows = {}
    for name in ["düşük", "normal", "yüksek", "tümü"]:
        m = seg.index if name == "tümü" else seg.index[seg == name]
        if len(m) == 0:
            continue
        e = p.loc[m] - y.loc[m]
        rows[name] = {
            "gun": len(m),
            "ort_gercek_kwh": y.loc[m].mean(),
            "ort_tahmin_kwh": p.loc[m].mean(),
            "MAE": e.abs().mean(),
            "ortalama_hata": e.mean(),
            "eksik_tahmin_orani_%": (e < 0).mean() * 100,
        }
    return pd.DataFrame(rows).T


def top_errors(y: pd.Series, p: pd.Series, n: int = 5) -> pd.DataFrame:
    e = p - y
    out = pd.DataFrame({"gercek_kwh": y, "tahmin_kwh": p, "hata_kwh": e, "mutlak_hata_kwh": e.abs()})
    out["yon"] = np.where(e > 0, "fazla tahmin", "eksik tahmin")
    return out.sort_values("mutlak_hata_kwh", ascending=False).head(n)
