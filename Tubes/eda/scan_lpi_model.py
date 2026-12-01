"""Cek korelasi late rate DataCo per negara vs LPI, dan uji cepat daya prediksi fitur pra-kirim.
Jalankan: python -P -E eda/scan_lpi_model.py  (dari folder Tubes)
"""
import json
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv(BASE / "dataco" / "DataCoSupplyChainDataset.csv", encoding="latin-1")
mp = pd.read_csv(BASE / "mapping_negara_dataco_iso3.csv", encoding="utf-8")

# --- mapping negara
df = df.merge(mp, left_on="Order Country", right_on="order_country", how="left")
tak = df[df.iso3.isna()]["Order Country"].value_counts()
print("negara tidak terpetakan:", len(tak), "| baris:", tak.sum())

# --- LPI 2016 & 2018
lpi = {}
for f in sorted((BASE / "lpi").glob("*.json")):
    _, rows = json.loads(f.read_text(encoding="utf-8"))
    for r in rows:
        if r["value"] is not None and r["date"] in ("2016", "2018") and r["countryiso3code"]:
            lpi.setdefault((r["countryiso3code"], r["date"]), {})[f.stem.split(".")[2]] = r["value"]
lp = pd.DataFrame([{"iso3": k[0], "tahun": k[1], **v} for k, v in lpi.items()])
lp16 = lp[lp.tahun == "2016"].set_index("iso3").drop(columns="tahun")

# baris yang tidak punya LPI 2016
ada = df.iso3.isin(lp16.index)
print("baris dengan LPI 2016:", ada.sum(), f"({ada.mean():.2%})")
print("negara tanpa LPI 2016:", sorted(df.loc[~ada, "iso3"].dropna().unique()))

# --- korelasi per negara (>= 200 baris)
g = df.groupby("iso3").agg(late=("Late_delivery_risk", "mean"), n=("Late_delivery_risk", "size"))
g = g[g.n >= 200].join(lp16, how="inner")
print(f"\nnegara (>=200 baris & ada LPI 2016): {len(g)}")
for c in ["OVRL", "TIME", "CUST", "INFR"]:
    print(f"korelasi Pearson late_rate vs LPI {c}: {g['late'].corr(g[c]):+.3f} | Spearman: {g['late'].rank().corr(g[c].rank()):+.3f}")

# late rate per kuartil LPI (level baris)
d = df[ada].join(lp16["OVRL"], on="iso3")
d["kel_lpi"] = pd.qcut(d["OVRL"], 4, labels=["Q1 rendah", "Q2", "Q3", "Q4 tinggi"])
print("\nlate rate per kuartil LPI overall (level baris):")
print(d.groupby("kel_lpi", observed=True)["Late_delivery_risk"].agg(["mean", "size"]).round(4))
print("\nlate rate per kuartil LPI x Shipping Mode:")
print(d.pivot_table(index="kel_lpi", columns="Shipping Mode", values="Late_delivery_risk", aggfunc="mean", observed=True).round(3))

# --- uji cepat model tanpa leakage
m = df[df["Delivery Status"] != "Shipping canceled"].copy()
# batas atas akurasi aturan sederhana "tebak per Shipping Mode" (tanpa sklearn)
r = m.groupby("Shipping Mode")["Late_delivery_risk"].mean()
acc_mode = (m["Shipping Mode"].map(r).apply(lambda v: max(v, 1 - v))).mean()
print(f"\nakurasi aturan 'tebak mayoritas per Shipping Mode': {acc_mode:.4f}")
for c in ["Market", "Customer Segment", "Department Name", "Type"]:
    rr = m.groupby(["Shipping Mode", c])["Late_delivery_risk"].mean()
    k = list(zip(m["Shipping Mode"], m[c]))
    a = pd.Series([rr[x] for x in k]).apply(lambda v: max(v, 1 - v)).mean()
    print(f"  + {c}: {a:.4f}")

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import accuracy_score, roc_auc_score
except ImportError:
    print("\n[sklearn belum terpasang, uji model dilewati]")
    raise SystemExit(0)

m = m.join(lp16[["OVRL"]], on="iso3")
m["OVRL"] = m["OVRL"].fillna(m["OVRL"].median())
od = pd.to_datetime(m["order date (DateOrders)"], format="%m/%d/%Y %H:%M")
m["bulan"], m["hari"], m["jam"] = od.dt.month, od.dt.dayofweek, od.dt.hour
fitur_kat = ["Shipping Mode", "Market", "Customer Segment", "Department Name", "Type", "Order Region"]
fitur_num = ["Order Item Quantity", "Sales", "Order Item Discount Rate", "Product Price", "OVRL", "bulan", "hari", "jam"]
X = pd.get_dummies(m[fitur_kat + fitur_num], columns=fitur_kat, dtype=int)
y = m["Late_delivery_risk"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

print(f"\n=== UJI MODEL (tanpa leakage, tanpa order canceled): n={len(m)}, late rate={y.mean():.3f} ===")
print("baseline tebak mayoritas:", round(max(y.mean(), 1 - y.mean()), 4))
mode_only = pd.get_dummies(m["Shipping Mode"], dtype=int)
mtr, mte = mode_only.loc[Xtr.index], mode_only.loc[Xte.index]
lr = LogisticRegression(max_iter=1000).fit(mtr, ytr)
print("LogReg hanya Shipping Mode -> acc", round(accuracy_score(yte, lr.predict(mte)), 4), "AUC", round(roc_auc_score(yte, lr.predict_proba(mte)[:, 1]), 4))
rf = RandomForestClassifier(n_estimators=150, min_samples_leaf=20, n_jobs=-1, random_state=42).fit(Xtr, ytr)
p = rf.predict_proba(Xte)[:, 1]
print("RandomForest semua fitur pra-kirim -> acc", round(accuracy_score(yte, p > 0.5), 4), "AUC", round(roc_auc_score(yte, p), 4))
imp = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False)
print("top 10 feature importance:"); print(imp.head(10).round(4).to_string())
