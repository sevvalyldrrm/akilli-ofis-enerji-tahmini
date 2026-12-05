"""Hedef sızıntısı ve kronolojik bölme testleri.

Çalıştırma:  pytest -v
Ham veri yoksa (python -m src.download_data çalıştırılmadıysa) testler atlanır.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import config as C
from src import data as D
from src import features as F
from src.split import chronological_split

ROOT = Path(__file__).resolve().parents[1]
Y = C.TARGET

pytestmark = pytest.mark.skipif(not C.RAW_FILE.exists(), reason="ham veri yok")


@pytest.fixture(scope="module")
def daily() -> pd.DataFrame:
    return D.valid_daily(D.aggregate_daily(D.load_raw()))


@pytest.fixture(scope="module")
def feats(daily) -> pd.DataFrame:
    return F.build_features(daily)


# ---------------------------------------------------------------------------
# 1) Gelecek verisi bozulunca geçmiş satırların özellikleri değişmemeli
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("cut", ["2016-02-15", "2016-04-01", "2016-05-10"])
def test_future_perturbation_does_not_change_features(daily, cut):
    """t gününden itibaren TÜM ölçümler (hedef + hava + lights) rastgele değiştirilir.

    t satırının tahmin anında mevcut özellikleri yalnızca t-1 ve öncesine bağlıysa
    hiçbiri değişmemelidir. t+1 ve sonrası değişebilir (beklenen).
    """
    cut = pd.Timestamp(cut)
    rng = np.random.default_rng(C.RANDOM_STATE)
    num = daily.select_dtypes("number").columns.drop(["n_obs", "coverage"])
    corrupted = daily.copy()
    corrupted[num] = corrupted[num].astype(float)
    mask = corrupted.index >= cut
    corrupted.loc[mask, num] = rng.normal(1e3, 1e2, size=(mask.sum(), len(num)))

    base = F.build_features(daily, dropna=False)
    pert = F.build_features(corrupted, dropna=False)

    cols = F.AVAILABLE_FEATURES
    pd.testing.assert_frame_equal(base.loc[:cut, cols], pert.loc[:cut, cols])
    # kontrol: hedef ve oracle hava t gününde gerçekten değişti (test anlamlı)
    assert base.loc[cut, Y] != pert.loc[cut, Y]
    assert base.loc[cut, "wx_t_t_out_mean"] != pert.loc[cut, "wx_t_t_out_mean"]


# ---------------------------------------------------------------------------
# 2) Gecikmeli özellikler elle hesaplanan değerlerle birebir aynı olmalı
# ---------------------------------------------------------------------------
def test_lag_and_rolling_alignment(daily, feats):
    y = daily[Y]
    for t in feats.index[::10]:
        prev7 = y.loc[t - pd.Timedelta(days=7): t - pd.Timedelta(days=1)]
        assert len(prev7) == 7 and prev7.index.max() < t
        assert feats.at[t, "lag_1"] == pytest.approx(y.loc[t - pd.Timedelta(days=1)])
        assert feats.at[t, "lag_7"] == pytest.approx(y.loc[t - pd.Timedelta(days=7)])
        assert feats.at[t, "roll3_mean"] == pytest.approx(prev7.iloc[-3:].mean())
        assert feats.at[t, "roll7_mean"] == pytest.approx(prev7.mean())
        assert feats.at[t, "roll7_std"] == pytest.approx(prev7.std())
        assert feats.at[t, "roll7_max"] == pytest.approx(prev7.max())


def test_weather_and_lights_come_from_previous_day(daily, feats):
    for t in feats.index[::10]:
        p = t - pd.Timedelta(days=1)
        assert feats.at[t, "t_out_mean_l1"] == pytest.approx(daily.at[p, "t_out_mean"])
        assert feats.at[t, "lights_kwh_l1"] == pytest.approx(daily.at[p, "lights_kwh"])
        assert feats.at[t, "hdd_l1"] == pytest.approx(max(0.0, C.HDD_BASE_TEMP - daily.at[p, "t_out_mean"]))


def test_no_feature_equals_target(feats):
    y = feats[Y]
    for col in F.AVAILABLE_FEATURES:
        assert not np.allclose(feats[col].to_numpy(float), y.to_numpy()), col
        assert abs(feats[col].corr(y)) < 0.99, col


# ---------------------------------------------------------------------------
# 3) Statik kontroller: negatif kaydırma yok, yasaklı kolonlar kullanılmıyor
# ---------------------------------------------------------------------------
def test_no_negative_shift_in_code():
    pattern = re.compile(r"\.shift\(\s*(periods\s*=\s*)?-")
    files = list((ROOT / "src").glob("*.py")) + list((ROOT / "notebooks").glob("*.ipynb"))
    offenders = [f.name for f in files if pattern.search(f.read_text(encoding="utf-8"))]
    assert offenders == [], f"Negatif shift bulundu: {offenders}"


def test_feature_sets_are_clean():
    forbidden = set(F.ORACLE_WEATHER) | {Y}
    for name, cols in F.FEATURE_SETS.items():
        assert not forbidden & set(cols), name
        for col in cols:
            for raw in C.RANDOM_COLUMNS + ["RH_6", "T6"]:
                assert raw.lower() not in col.lower(), (name, col)
    dd = F.data_dictionary().set_index("ozellik")
    for col in F.AVAILABLE_FEATURES:
        assert dd.at[col, "tahmin_aninda_mevcut"].startswith("Evet"), col


# ---------------------------------------------------------------------------
# 4) Kronolojik bölme
# ---------------------------------------------------------------------------
def test_chronological_split(feats):
    parts = chronological_split(feats)
    tr, va, te = parts["train"], parts["valid"], parts["test"]
    assert tr.index.max() < va.index.min()
    assert va.index.max() < te.index.min()
    assert len(tr) + len(va) + len(te) == len(feats)
    assert not (set(tr.index) & set(va.index) | set(va.index) & set(te.index) | set(tr.index) & set(te.index))
    n = len(feats)
    assert 0.65 <= len(tr) / n <= 0.70
    assert 0.15 <= len(va) / n <= 0.20
    assert 0.15 <= len(te) / n <= 0.20


def test_enough_days(daily, feats):
    assert len(daily) >= 90
    assert len(feats) >= 90
