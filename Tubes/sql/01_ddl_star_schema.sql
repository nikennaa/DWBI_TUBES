-- Star schema Hotel Booking (Pariwisata & Perhotelan) - MySQL 8 (Aiven)
-- Grain fact_booking: satu baris = satu reservasi (booking_id) setelah deduplikasi.

CREATE TABLE IF NOT EXISTS dim_date (
  date_key        INT PRIMARY KEY,          -- yyyymmdd
  full_date       DATE NOT NULL,
  year_num        SMALLINT NOT NULL,
  quarter_num     TINYINT NOT NULL,
  month_num       TINYINT NOT NULL,
  month_name      VARCHAR(12) NOT NULL,
  week_of_year    TINYINT NOT NULL,
  day_of_month    TINYINT NOT NULL,
  day_name        VARCHAR(10) NOT NULL,
  is_weekend      TINYINT(1) NOT NULL,
  season          VARCHAR(10) NOT NULL      -- Winter/Spring/Summer/Autumn (belahan utara, lokasi hotel Portugal)
);

CREATE TABLE IF NOT EXISTS dim_hotel (
  hotel_key   INT AUTO_INCREMENT PRIMARY KEY,
  hotel_type  VARCHAR(20) NOT NULL UNIQUE   -- City Hotel / Resort Hotel
);

CREATE TABLE IF NOT EXISTS dim_country (     -- data pendukung: ISO 3166 (datasets/country-codes)
  country_key   INT AUTO_INCREMENT PRIMARY KEY,
  iso3          VARCHAR(5) NOT NULL UNIQUE,
  country_name  VARCHAR(100) NOT NULL,
  region_name   VARCHAR(30) NOT NULL,
  sub_region    VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_channel (
  channel_key           INT AUTO_INCREMENT PRIMARY KEY,
  market_segment        VARCHAR(20) NOT NULL,
  distribution_channel  VARCHAR(20) NOT NULL,
  is_direct             TINYINT(1) NOT NULL,
  UNIQUE KEY uq_channel (market_segment, distribution_channel)
);

CREATE TABLE IF NOT EXISTS dim_room (
  room_key       INT AUTO_INCREMENT PRIMARY KEY,
  room_type      VARCHAR(2) NOT NULL UNIQUE  -- reserved_room_type (A..P)
);

CREATE TABLE IF NOT EXISTS dim_booking_terms (
  terms_key      INT AUTO_INCREMENT PRIMARY KEY,
  meal           VARCHAR(10) NOT NULL,
  deposit_type   VARCHAR(15) NOT NULL,
  customer_type  VARCHAR(20) NOT NULL,
  UNIQUE KEY uq_terms (meal, deposit_type, customer_type)
);

CREATE TABLE IF NOT EXISTS fact_booking (
  booking_id               INT PRIMARY KEY,
  arrival_date_key         INT NOT NULL,
  status_date_key          INT NOT NULL,     -- reservation_status_date
  hotel_key                INT NOT NULL,
  country_key              INT NOT NULL,
  channel_key              INT NOT NULL,
  room_key                 INT NOT NULL,
  terms_key                INT NOT NULL,
  -- measures
  lead_time                INT NOT NULL,
  total_nights             INT NOT NULL,
  adults                   TINYINT NOT NULL,
  children                 TINYINT NOT NULL,
  babies                   TINYINT NOT NULL,
  adr                      DECIMAL(10,2) NOT NULL,
  room_revenue             DECIMAL(12,2) NOT NULL,  -- adr * total_nights
  is_canceled              TINYINT(1) NOT NULL,
  is_repeated_guest        TINYINT(1) NOT NULL,
  previous_cancellations   INT NOT NULL,
  previous_bookings_kept   INT NOT NULL,
  booking_changes          INT NOT NULL,
  days_in_waiting_list     INT NOT NULL,
  parking_spaces           TINYINT NOT NULL,
  special_requests         TINYINT NOT NULL,
  CONSTRAINT fk_f_adate   FOREIGN KEY (arrival_date_key) REFERENCES dim_date(date_key),
  CONSTRAINT fk_f_sdate   FOREIGN KEY (status_date_key)  REFERENCES dim_date(date_key),
  CONSTRAINT fk_f_hotel   FOREIGN KEY (hotel_key)   REFERENCES dim_hotel(hotel_key),
  CONSTRAINT fk_f_country FOREIGN KEY (country_key) REFERENCES dim_country(country_key),
  CONSTRAINT fk_f_channel FOREIGN KEY (channel_key) REFERENCES dim_channel(channel_key),
  CONSTRAINT fk_f_room    FOREIGN KEY (room_key)    REFERENCES dim_room(room_key),
  CONSTRAINT fk_f_terms   FOREIGN KEY (terms_key)   REFERENCES dim_booking_terms(terms_key),
  INDEX ix_f_arrival (arrival_date_key),
  INDEX ix_f_canceled (is_canceled)
);

-- Hasil model prediktif (diisi skrip Python 03_model_cancellation.py)
CREATE TABLE IF NOT EXISTS fact_cancel_prediction (
  booking_id        INT PRIMARY KEY,
  cancel_prob       DECIMAL(6,5) NOT NULL,
  predicted_cancel  TINYINT(1) NOT NULL,
  is_test_set       TINYINT(1) NOT NULL,   -- 1 = baris uji (tidak dipakai melatih)
  model_name        VARCHAR(40) NOT NULL,
  CONSTRAINT fk_p_booking FOREIGN KEY (booking_id) REFERENCES fact_booking(booking_id)
);

-- Target KPI (agar status dihitung di DW, bukan di dashboard)
CREATE TABLE IF NOT EXISTS dim_kpi_target (
  kpi_code      VARCHAR(5) PRIMARY KEY,
  kpi_name      VARCHAR(80) NOT NULL,
  direction     VARCHAR(6) NOT NULL,       -- HIGHER / LOWER
  baseline_val  DECIMAL(16,4) NOT NULL,    -- Jan-Agu 2016
  target_val    DECIMAL(16,4) NOT NULL,
  unit          VARCHAR(10) NOT NULL
);
