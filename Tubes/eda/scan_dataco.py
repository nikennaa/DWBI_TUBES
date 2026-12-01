"""Scan awal struktur DataCo Smart Supply Chain + LPI World Bank.
Jalankan: python -I eda/scan_dataco.py  (dari folder Tubes)
"""
import json
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent / "data"
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 200)

df = pd.read_csv(BASE / "dataco" / "DataCoSupplyChainDataset.csv", encoding="latin-1")
print("=== BENTUK ===")
print(df.shape)

print("\n=== KOLOM: tipe, null, unique, contoh ===")
info = pd.DataFrame({
    "dtype": df.dtypes.astype(str),
    "null": df.isna().sum(),
    "unique": df.nunique(),
    "contoh": [str(df[c].dropna().iloc[0])[:40] if df[c].notna().any() else "" for c in df.columns],
})
print(info.to_string())

print("\n=== DUPLIKAT ===")
print("baris duplikat penuh:", df.duplicated().sum())
print("Order Id unik:", df["Order Id"].nunique(), "| Order Item Id unik:", df["Order Item Id"].nunique())

print("\n=== TANGGAL ===")
for c in ["order date (DateOrders)", "shipping date (DateOrders)"]:
    d = pd.to_datetime(df[c], format="%m/%d/%Y %H:%M", errors="coerce")
    print(f"{c}: min={d.min()} max={d.max()} gagal_parse={d.isna().sum()}")
od = pd.to_datetime(df["order date (DateOrders)"], format="%m/%d/%Y %H:%M")
print("\nOrder per tahun-bulan (jumlah baris):")
print(od.dt.to_period("M").value_counts().sort_index().to_string())

print("\n=== KATEGORIKAL KUNCI ===")
for c in ["Type", "Delivery Status", "Late_delivery_risk", "Shipping Mode", "Order Status",
          "Customer Segment", "Market", "Order Region", "Department Name", "Customer Country"]:
    print(f"\n-- {c}")
    print(df[c].value_counts(dropna=False).head(25).to_string())

print("\n=== JADWAL vs AKTUAL ===")
df["selisih"] = df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
print(pd.crosstab(df["Shipping Mode"], df["Days for shipment (scheduled)"]))
print("\nSelisih hari (real - scheduled) per Shipping Mode:")
print(df.groupby("Shipping Mode")["selisih"].describe())
print("\nKonsistensi Late_delivery_risk vs (selisih > 0):")
print(pd.crosstab(df["Late_delivery_risk"], df["selisih"] > 0))
print("\nLate rate per Shipping Mode:")
print(df.groupby("Shipping Mode")["Late_delivery_risk"].mean().round(4))
print("\nLate rate per tahun:")
print(df.groupby(od.dt.year)["Late_delivery_risk"].agg(["mean", "size"]).round(4))

print("\n=== NUMERIK ===")
num = ["Sales", "Order Item Total", "Order Profit Per Order", "Benefit per order",
       "Order Item Discount Rate", "Order Item Quantity", "Product Price"]
print(df[num].describe().T.round(2))

print("\n=== NEGARA TUJUAN (Order Country) ===")
oc = df["Order Country"].value_counts()
print("jumlah negara:", len(oc))
print(oc.head(40).to_string())

print("\n=== LATE RATE PER NEGARA (>= 500 baris) ===")
g = df.groupby("Order Country")["Late_delivery_risk"].agg(["mean", "size"])
g = g[g["size"] >= 500].sort_values("mean")
print("negara dengan >=500 baris:", len(g))
print("late rate min/max/std antarnegara:", g["mean"].min().round(4), g["mean"].max().round(4), g["mean"].std().round(4))
print(pd.concat([g.head(8), g.tail(8)]).round(4).to_string())

print("\n=== LPI WORLD BANK ===")
for f in sorted((BASE / "lpi").glob("*.json")):
    meta, rows = json.loads(f.read_text(encoding="utf-8"))
    lp = pd.DataFrame([{"iso3": r["countryiso3code"], "negara": r["country"]["value"],
                        "tahun": r["date"], "nilai": r["value"]} for r in rows])
    lp = lp.dropna(subset=["nilai"])
    print(f"{f.stem}: total baris={meta['total']} berisi_nilai={len(lp)} tahun={sorted(lp['tahun'].unique())}")
    print("   negara (iso3 terisi) tahun 2018:", lp[(lp.tahun == '2018') & (lp.iso3 != '')].shape[0])
