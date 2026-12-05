"""reports/rapor.md -> reports/rapor.html (görseller gömülü, tek dosya).

Raporda `{{tablo:DOSYA.csv|kolon1,kolon2,...}}` biçimindeki yer tutucular,
reports/tables/ altındaki CSV dosyalarından üretilen Markdown tablolarıyla değiştirilir.
Kolon listesi verilmezse tüm kolonlar kullanılır. `{{paketler}}` ise requirements-lock.txt
içeriğini tabloya çevirir. Böylece rapordaki tablolar her zaman notebook çıktılarıyla aynıdır.

Kullanım:  python -m src.build_report
"""
from __future__ import annotations

import base64
import re

import mistune
import pandas as pd

from src import config as C

SRC = C.REPORTS / "rapor.md"
OUT_MD = C.REPORTS / "rapor_derlenmis.md"
OUT_HTML = C.REPORTS / "rapor.html"

CSS = """
body { font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; color: #191919;
       max-width: 980px; margin: 2rem auto; padding: 0 1.5rem; line-height: 1.55; font-size: 15px; }
h1 { font-size: 1.9rem; border-bottom: 2px solid #257de0; padding-bottom: .4rem; }
h2 { font-size: 1.4rem; margin-top: 2.4rem; border-bottom: 1px solid #e6e6e6; padding-bottom: .25rem;
     page-break-before: auto; }
h3 { font-size: 1.12rem; margin-top: 1.6rem; }
table { border-collapse: collapse; margin: .8rem 0 1.2rem; font-size: 13px; display: block;
        overflow-x: auto; }
th, td { border: 1px solid #e0e0e0; padding: 4px 8px; text-align: left; vertical-align: top; }
th { background: #f5f7fa; }
tr:nth-child(even) td { background: #fbfbfb; }
img { max-width: 100%; margin: .6rem 0 .2rem; }
code { background: #f3f3f3; padding: 1px 4px; border-radius: 3px; font-size: 92%; }
pre { background: #f6f6f6; padding: .8rem; overflow-x: auto; border-radius: 4px; font-size: 13px; }
blockquote { border-left: 4px solid #257de0; margin: 1rem 0; padding: .3rem 1rem; background: #f4f8fd; }
.caption, em { color: #444; }
@media print { body { max-width: none; font-size: 12px; } h2 { page-break-before: always; } }
"""


def _fmt(v):
    if pd.isna(v):
        return ""
    if isinstance(v, float):
        return f"{v:,.3f}".rstrip("0").rstrip(".") if abs(v) < 1000 else f"{v:,.1f}"
    return str(v)


def csv_to_md(name: str, cols: list[str] | None) -> str:
    df = pd.read_csv(C.TABLES / name)
    if df.columns[0].startswith("Unnamed"):
        df = df.rename(columns={df.columns[0]: ""})
    if cols:
        df = df[cols]
    head = "| " + " | ".join(str(c) for c in df.columns) + " |"
    sep = "|" + "---|" * len(df.columns)
    body = ["| " + " | ".join(_fmt(v).replace("|", "/") for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join([head, sep, *body])


def packages_md() -> str:
    lines = [ln for ln in (C.ROOT / "requirements-lock.txt").read_text().splitlines() if "==" in ln]
    rows = ["| Paket | Sürüm |", "|---|---|", "| Python | 3.13.9 |"]
    rows += [f"| {p} | {v} |" for p, v in (ln.split("==") for ln in lines)]
    return "\n".join(rows)


def render() -> None:
    text = SRC.read_text(encoding="utf-8")

    def table(m):
        name = m.group(1).strip()
        cols = [c.strip() for c in m.group(2).split(",")] if m.group(2) else None
        return csv_to_md(name, cols)

    text = re.sub(r"\{\{tablo:([^|}]+)(?:\|([^}]+))?\}\}", table, text)
    text = text.replace("{{paketler}}", packages_md())
    OUT_MD.write_text(text, encoding="utf-8")

    md = mistune.create_markdown(plugins=["table", "strikethrough"], escape=False)
    html = md(text)

    def embed(m):
        src = m.group(1)
        path = C.REPORTS / src
        if not path.exists():
            raise FileNotFoundError(path)
        data = base64.b64encode(path.read_bytes()).decode()
        return f'src="data:image/png;base64,{data}"'

    html = re.sub(r'src="(figures/[^"]+\.png)"', embed, html)
    doc = (f"<!DOCTYPE html>\n<html lang='tr'><head><meta charset='utf-8'>"
           f"<title>Akıllı Ofis Enerji Planlama ve Tüketim Tahmin Sistemi — Proje Raporu</title>"
           f"<style>{CSS}</style></head><body>\n{html}\n</body></html>")
    OUT_HTML.write_text(doc, encoding="utf-8")
    print(f"Yazıldı: {OUT_MD.relative_to(C.ROOT)} ve {OUT_HTML.relative_to(C.ROOT)} "
          f"({OUT_HTML.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    render()
