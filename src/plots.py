"""Rapor görselleri için ortak matplotlib stili ve kaydetme yardımcısı.

Renkler doğrulanmış kategorik paletten sabit sırayla alınır (renk körlüğüne
uygun komşu çiftler). Durum renkleri (kırmızı vb.) seri rengi olarak kullanılmaz.
"""
from __future__ import annotations

import matplotlib.pyplot as plt

from src import config as C

# Kategorik slotlar (sabit sıra, döngüye sokulmaz)
BLUE = "#257de0"
ORANGE = "#f47230"
AQUA = "#00b894"
YELLOW = "#f2a600"
# Nötrler
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
NEUTRAL = "#b3b3b3"
# Durum (yalnızca "dışlandı / kritik" işaretleri için, etiketle birlikte)
CRITICAL = "#d03b3b"


def setup() -> None:
    plt.rcParams.update({
        "figure.figsize": (10, 4.2),
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelcolor": TEXT_2,
        "axes.edgecolor": NEUTRAL,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": TEXT_2,
        "ytick.color": TEXT_2,
        "text.color": TEXT,
        "lines.linewidth": 2,
        "legend.frameon": False,
        "axes.prop_cycle": plt.cycler(color=[BLUE, ORANGE, AQUA, YELLOW]),
    })


def save(fig, name: str) -> None:
    """Görseli reports/figures/<name>.png olarak kaydeder."""
    C.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(C.FIGURES / f"{name}.png")
