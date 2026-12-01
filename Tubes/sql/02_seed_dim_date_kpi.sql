-- dim_date 2014-01-01 s.d. 2017-12-31 (kunci yyyymmdd), baris negara UNK, dan target KPI
INSERT INTO dim_date
SELECT CAST(DATE_FORMAT(dt,'%Y%m%d') AS UNSIGNED), dt, YEAR(dt), QUARTER(dt), MONTH(dt), MONTHNAME(dt), WEEK(dt,3), DAY(dt), DAYNAME(dt),
       IF(DAYOFWEEK(dt) IN (1,7),1,0),
       CASE WHEN MONTH(dt) IN (12,1,2) THEN 'Winter' WHEN MONTH(dt) IN (3,4,5) THEN 'Spring' WHEN MONTH(dt) IN (6,7,8) THEN 'Summer' ELSE 'Autumn' END
FROM (SELECT DATE_ADD(DATE '2014-01-01', INTERVAL (a.n + 10*b.n + 100*c.n + 1000*e.n) DAY) AS dt
      FROM (SELECT 0 n UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9) a,
           (SELECT 0 n UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9) b,
           (SELECT 0 n UNION SELECT 1 UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5 UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9) c,
           (SELECT 0 n UNION SELECT 1) e) g
WHERE dt <= DATE '2017-12-31';
INSERT INTO dim_country (iso3,country_name,region_name,sub_region) VALUES ('UNK','Tidak diketahui','Tidak diketahui','Tidak diketahui');
INSERT INTO dim_kpi_target VALUES
('F1','Room revenue booking terkonfirmasi (+15% YoY)','HIGHER',7172670.84,8248571.47,'EUR'),
('F2','Average Daily Rate (ADR)','HIGHER',101.95,110.00,'EUR'),
('F3','Room-nights terjual (+10% YoY)','HIGHER',70353,77388,'malam'),
('F4','Tingkat pembatalan','LOWER',25.72,25.00,'%'),
('F5','Revenue hilang akibat pembatalan','LOWER',31.60,30.00,'%'),
('F6','Porsi revenue kanal Direct+Corporate','HIGHER',18.20,20.00,'%');
