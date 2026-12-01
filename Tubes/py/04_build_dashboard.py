"""Membangun dashboard HTML statis dari DW (pratinjau lokal; kueri yang sama dipakai untuk Metabase, lihat sql/04_dashboard_queries.sql)."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from dwdb import engine, ROOT

e = engine()
q = lambda s: pd.read_sql(s, e)
kpi = q("SELECT * FROM v_kpi_status ORDER BY kpi_code")
trend = q("""SELECT d.year_num y, d.month_num m, SUM(CASE WHEN is_canceled=0 THEN room_revenue END) rev, 100*AVG(is_canceled) canc
             FROM fact_booking f JOIN dim_date d ON d.date_key=f.arrival_date_key WHERE d.month_num<=8 AND d.year_num IN (2016,2017)
             GROUP BY 1,2 ORDER BY 1,2""")
seg = q("""SELECT ch.market_segment seg, COUNT(*) n, 100*AVG(is_canceled) canc FROM fact_booking f JOIN dim_channel ch USING(channel_key)
           JOIN dim_date d ON d.date_key=f.arrival_date_key WHERE d.year_num=2017 AND d.month_num<=8 GROUP BY 1 ORDER BY canc DESC""")
hot = q("""SELECT h.hotel_type hotel, 100*AVG(is_canceled) canc, SUM(CASE WHEN is_canceled=0 THEN room_revenue END)/SUM(CASE WHEN is_canceled=0 THEN total_nights END) adr
           FROM fact_booking f JOIN dim_hotel h USING(hotel_key) JOIN dim_date d ON d.date_key=f.arrival_date_key
           WHERE d.year_num=2017 AND d.month_num<=8 GROUP BY 1""")
dep = q("""SELECT t.deposit_type dep, COUNT(*) n, 100*AVG(is_canceled) canc FROM fact_booking f JOIN dim_booking_terms t USING(terms_key) GROUP BY 1""")
risk = q("""SELECT CASE WHEN cancel_prob<0.2 THEN '0-20' WHEN cancel_prob<0.4 THEN '20-40' WHEN cancel_prob<0.6 THEN '40-60' WHEN cancel_prob<0.8 THEN '60-80' ELSE '80-100' END b,
            COUNT(*) n, AVG(is_canceled) real_rate FROM fact_cancel_prediction p JOIN fact_booking f USING(booking_id) WHERE p.is_test_set=1 GROUP BY 1 ORDER BY 1""")
atrisk = q("""SELECT SUM(f.room_revenue) rev FROM fact_cancel_prediction p JOIN fact_booking f USING(booking_id)
              JOIN dim_date d ON d.date_key=f.arrival_date_key WHERE d.year_num=2017 AND d.month_num<=8 AND p.cancel_prob>=0.5""").iloc[0, 0]
metrics = json.loads((ROOT / 'data' / 'model_metrics.json').read_text())
best = metrics['results'][metrics['best']]

# model_metrics.json dari run CSV lama; hitung ulang dari DW agar konsisten
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score
t = q("SELECT f.is_canceled y, p.cancel_prob pr, p.predicted_cancel yh FROM fact_cancel_prediction p JOIN fact_booking f USING(booking_id) WHERE p.is_test_set=1")
best = dict(roc_auc=roc_auc_score(t.y, t.pr), accuracy=accuracy_score(t.y, t.yh), precision=precision_score(t.y, t.yh), recall=recall_score(t.y, t.yh), f1=f1_score(t.y, t.yh), n=len(t))

data = dict(kpi=kpi.to_dict('records'), trend=trend.to_dict('records'), seg=seg.to_dict('records'), hot=hot.to_dict('records'), dep=dep.to_dict('records'),
            risk=risk.to_dict('records'), atrisk=float(atrisk), best=best, model=metrics['best'])
html = (Path(__file__).parent / 'dashboard_template.html').read_text(encoding='utf-8').replace('/*CHARTJS*/', (Path(__file__).parent / 'chart.umd.min.js').read_text(encoding='utf-8')).replace('/*DATA*/', 'const D=' + json.dumps(data, default=float) + ';')
out = ROOT / 'dashboard'; out.mkdir(exist_ok=True)
(out / 'index.html').write_text(html, encoding='utf-8')
print('dashboard/index.html', len(html))
