"""Baseline'lar ve sklearn Pipeline tabanlı modeller.

Ön işleme (imputation, ölçekleme, one-hot) Pipeline içindedir; `fit` yalnızca
kendisine verilen (eğitim) verisinde öğrenir, doğrulama/test verisine sadece `transform` uygulanır.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src import config as C

CATEGORICAL = ["dow"]
BINARY = ["is_weekend", "is_holiday"]


# ---------------------------------------------------------------------------
# Baseline'lar: öğrenme yok, tahmin anında mevcut tek bir kolondan okunur
# ---------------------------------------------------------------------------
class ColumnBaseline:
    """Tahmin = belirli bir özellik kolonu (örn. lag_1)."""

    def __init__(self, column: str):
        self.column = column

    def fit(self, X, y=None):
        return self

    def predict(self, X):
        return X[self.column].to_numpy(dtype=float)


class TrainMeanBaseline:
    """Tahmin = eğitim dönemi ortalaması (sabit)."""

    def fit(self, X, y):
        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.mean_)


BASELINES = {
    "naive_lag1": ("Dünkü tüketim (lag_1)", lambda: ColumnBaseline("lag_1")),
    "naive_lag7": ("Geçen haftanın aynı günü (lag_7)", lambda: ColumnBaseline("lag_7")),
    "roll7_ortalama": ("Son 7 gün ortalaması", lambda: ColumnBaseline("roll7_mean")),
    "egitim_ortalamasi": ("Eğitim dönemi ortalaması (sabit)", lambda: TrainMeanBaseline()),
}


# ---------------------------------------------------------------------------
# Pipeline'lar
# ---------------------------------------------------------------------------
def _preprocessor(features: list[str], scale: bool) -> ColumnTransformer:
    cat = [c for c in features if c in CATEGORICAL]
    binary = [c for c in features if c in BINARY]
    num = [c for c in features if c not in cat + binary]
    num_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    transformers = [("num", Pipeline(num_steps), num)]
    if cat:
        transformers.append(("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat))
    if binary:
        transformers.append(("bin", SimpleImputer(strategy="most_frequent"), binary))
    return ColumnTransformer(transformers, verbose_feature_names_out=False)


def make_ridge(features: list[str], alpha: float = 1.0) -> Pipeline:
    return Pipeline([
        ("prep", _preprocessor(features, scale=True)),
        ("model", Ridge(alpha=alpha)),
    ])


def make_hgb(features: list[str], **params) -> Pipeline:
    defaults = dict(max_iter=200, learning_rate=0.05, max_depth=3, min_samples_leaf=10,
                    l2_regularization=1.0, random_state=C.RANDOM_STATE)
    defaults.update(params)
    return Pipeline([
        ("prep", _preprocessor(features, scale=False)),
        ("model", HistGradientBoostingRegressor(**defaults)),
    ])


def fit_timed(model, X, y):
    t0 = time.perf_counter()
    model.fit(X, y)
    return model, time.perf_counter() - t0


def ridge_coefficients(pipe: Pipeline) -> pd.Series:
    names = pipe.named_steps["prep"].get_feature_names_out()
    return pd.Series(pipe.named_steps["model"].coef_, index=names)


def cv_predictions(make, data: pd.DataFrame, features: list[str] | None,
                   n_splits: int = C.CV_SPLITS, test_size: int = C.CV_TEST_SIZE) -> pd.DataFrame:
    """Genişleyen pencereli zaman serisi CV: her katta model yalnızca geçmiş günlerle eğitilir.

    `make` her çağrıldığında yeni (fit edilmemiş) bir model döndürmelidir.
    Dönen tablo: tarih, kat no, gerçek, tahmin.
    """
    tss = TimeSeriesSplit(n_splits=n_splits, test_size=test_size)
    out = []
    for k, (tr_idx, te_idx) in enumerate(tss.split(data)):
        tr, te = data.iloc[tr_idx], data.iloc[te_idx]
        cols = features if features is not None else data.columns
        model = make().fit(tr[cols], tr[C.TARGET])
        out.append(pd.DataFrame({"fold": k, "y": te[C.TARGET], "pred": model.predict(te[cols])},
                                index=te.index))
    return pd.concat(out)
