"""Kronolojik eğitim / doğrulama / final test bölmesi."""
from __future__ import annotations

import pandas as pd

from src import config as C


def chronological_split(
    df: pd.DataFrame,
    train_frac: float = C.TRAIN_FRAC,
    valid_frac: float = C.VALID_FRAC,
) -> dict[str, pd.DataFrame]:
    """Tarihe göre sıralı tabloyu karıştırmadan üç ardışık parçaya böler."""
    if not df.index.is_monotonic_increasing:
        raise ValueError("Tablo tarihe göre artan sırada olmalı.")
    n = len(df)
    n_train = int(round(n * train_frac))
    n_valid = int(round(n * valid_frac))
    return {
        "train": df.iloc[:n_train],
        "valid": df.iloc[n_train:n_train + n_valid],
        "test": df.iloc[n_train + n_valid:],
    }


def split_summary(parts: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Her parçanın gün sayısı, oranı ve tarih aralığı."""
    n = sum(len(p) for p in parts.values())
    rows = {
        name: {
            "gun": len(p),
            "oran_%": round(len(p) / n * 100, 1),
            "baslangic": p.index.min().date(),
            "bitis": p.index.max().date(),
        }
        for name, p in parts.items()
    }
    return pd.DataFrame(rows).T
