-- Kueri siap tempel sebagai "Native query" di Metabase (satu kartu per kueri)
-- K1 Kartu KPI + status
SELECT kpi_code, kpi_name, actual, target_val, pencapaian_pct, status FROM v_kpi_status ORDER BY kpi_code;
-- K2 Tren revenue bulanan (Jan-Agu, 2016 vs 2017)
SELECT d.year_num, d.month_num, SUM(CASE WHEN is_canceled=0 THEN room_revenue END) revenue FROM fact_booking f JOIN dim_date d ON d.date_key=f.arrival_date_key WHERE d.month_num<=8 AND d.year_num IN (2016,2017) GROUP BY 1,2 ORDER BY 1,2;
-- K3 Pembatalan per segmen pasar 2017
SELECT ch.market_segment, 100*AVG(is_canceled) cancel_pct FROM fact_booking f JOIN dim_channel ch USING(channel_key) JOIN dim_date d ON d.date_key=f.arrival_date_key WHERE d.year_num=2017 AND d.month_num<=8 GROUP BY 1 ORDER BY 2 DESC;
-- K4 Pembatalan per deposit
SELECT t.deposit_type, 100*AVG(is_canceled) cancel_pct FROM fact_booking f JOIN dim_booking_terms t USING(terms_key) GROUP BY 1;
-- K5 Kalibrasi prediksi (data uji)
SELECT FLOOR(cancel_prob*5)*20 AS batas_bawah_skor_pct, COUNT(*) n, 100*AVG(is_canceled) pembatalan_nyata_pct FROM fact_cancel_prediction p JOIN fact_booking f USING(booking_id) WHERE p.is_test_set=1 GROUP BY 1 ORDER BY 1;
