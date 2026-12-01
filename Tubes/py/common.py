"""Aturan pembersihan yang sama dengan transformasi Pentaho (dipakai EDA, validasi ETL, dan model)."""
import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']

def load_clean():
    d = pd.read_csv(ROOT/'data'/'hotels.csv')
    d = d.drop_duplicates().reset_index(drop=True)
    d['children'] = d.children.fillna(0).astype(int)
    d['country'] = d.country.fillna('UNK').replace({'CN': 'CHN', 'TMP': 'TLS'})
    d = d[(d.adr >= 0) & (d.adr < 1000)]
    d = d[(d.adults + d.children + d.babies) > 0]
    d['total_nights'] = d.stays_in_weekend_nights + d.stays_in_week_nights
    d = d[d.total_nights > 0].reset_index(drop=True)
    d['month_num'] = d.arrival_date_month.map({m: i for i, m in enumerate(MONTHS, 1)})
    d['room_revenue'] = (d.adr * d.total_nights).round(2)
    d['booking_id'] = range(1, len(d) + 1)
    return d

def kpis(d, year):
    s = d[(d.arrival_date_year == year) & (d.month_num <= 8)]
    k = s[s.is_canceled == 0]
    direct = k[k.market_segment.isin(['Direct', 'Corporate'])]
    return {
        'F1': k.room_revenue.sum(),
        'F2': k.room_revenue.sum() / k.total_nights.sum(),
        'F3': k.total_nights.sum(),
        'F4': s.is_canceled.mean() * 100,
        'F5': s[s.is_canceled == 1].room_revenue.sum() / s.room_revenue.sum() * 100,
        'F6': direct.room_revenue.sum() / k.room_revenue.sum() * 100,
    }
