-- View KPI: aktual Jan-Agu 2017 vs target; status dihitung di DW
CREATE OR REPLACE VIEW v_kpi_status AS
WITH a AS (
  SELECT f.*, d.year_num, d.month_num, ch.is_direct
  FROM fact_booking f JOIN dim_date d ON d.date_key = f.arrival_date_key JOIN dim_channel ch USING(channel_key)
  WHERE d.year_num = 2017 AND d.month_num <= 8),
v AS (
  SELECT 'F1' kpi_code, SUM(CASE WHEN is_canceled=0 THEN room_revenue END) actual FROM a
  UNION ALL SELECT 'F2', SUM(CASE WHEN is_canceled=0 THEN room_revenue END)/SUM(CASE WHEN is_canceled=0 THEN total_nights END) FROM a
  UNION ALL SELECT 'F3', SUM(CASE WHEN is_canceled=0 THEN total_nights END) FROM a
  UNION ALL SELECT 'F4', 100*AVG(is_canceled) FROM a
  UNION ALL SELECT 'F5', 100*SUM(CASE WHEN is_canceled=1 THEN room_revenue END)/SUM(room_revenue) FROM a
  UNION ALL SELECT 'F6', 100*SUM(CASE WHEN is_canceled=0 AND is_direct=1 THEN room_revenue END)/SUM(CASE WHEN is_canceled=0 THEN room_revenue END) FROM a)
SELECT t.kpi_code, t.kpi_name, t.direction, t.unit, t.baseline_val, t.target_val, ROUND(v.actual,2) actual,
       ROUND(CASE WHEN t.direction='HIGHER' THEN v.actual/t.target_val ELSE t.target_val/v.actual END*100,1) pencapaian_pct,
       CASE WHEN (t.direction='HIGHER' AND v.actual>=t.target_val) OR (t.direction='LOWER' AND v.actual<=t.target_val) THEN 'Tercapai' ELSE 'Tidak tercapai' END status
FROM dim_kpi_target t JOIN v USING(kpi_code);
