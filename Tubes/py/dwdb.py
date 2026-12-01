"""Koneksi ke DW (lokal MariaDB atau Aiven MySQL) memakai file env. Pemakaian: python script.py [.env.local]"""
import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
ROOT = Path(__file__).resolve().parents[1]

def engine(envfile=None):
    envfile = Path(envfile or (sys.argv[1] if len(sys.argv) > 1 else ROOT / '.env'))
    cfg = dict(l.split('=', 1) for l in envfile.read_text().splitlines() if '=' in l and not l.startswith('#'))
    url = URL.create('mysql+pymysql', cfg['DB_USER'], cfg.get('DB_PASSWORD') or None, cfg['DB_HOST'], int(cfg['DB_PORT']), cfg['DB_NAME'])
    args = {} if cfg.get('DB_SSLMODE', 'DISABLED') == 'DISABLED' else {'ssl': {'ca': str(ROOT / 'ca.pem')} if (ROOT / 'ca.pem').exists() else {'check_hostname': False}}
    return create_engine(url, connect_args=args)

FEATURE_SQL = """
SELECT f.booking_id, h.hotel_type AS hotel, c.iso3 AS country, ch.market_segment, ch.distribution_channel,
       t.deposit_type, t.customer_type, t.meal, r.room_type AS reserved_room_type,
       f.lead_time, d.month_num, d.week_of_year AS arrival_date_week_number, f.total_nights, f.adults, f.children, f.babies, f.adr,
       f.is_repeated_guest, f.previous_cancellations, f.previous_bookings_kept AS previous_bookings_not_canceled, f.booking_changes,
       f.days_in_waiting_list, f.parking_spaces AS required_car_parking_spaces, f.special_requests AS total_of_special_requests, f.is_canceled
FROM fact_booking f JOIN dim_hotel h USING(hotel_key) JOIN dim_country c USING(country_key) JOIN dim_channel ch USING(channel_key)
JOIN dim_booking_terms t USING(terms_key) JOIN dim_room r USING(room_key) JOIN dim_date d ON d.date_key = f.arrival_date_key
"""
