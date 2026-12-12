-- Hospital Operations Analytics — analytical SQL queries (SQLite)
-- Run against hospital.db, e.g.:  sqlite3 hospital.db < sql/queries.sql

-- 1) Headline KPIs: scheduled, completed, cancelled, cancellation rate
SELECT COUNT(*) AS scheduled,
       SUM(status = 'Completed') AS completed,
       SUM(status = 'Cancelled') AS cancelled,
       ROUND(100.0 * AVG(status = 'Cancelled'), 1) AS cancellation_rate_pct,
       ROUND(SUM(revenue_usd) / 1e6, 2) AS revenue_usd_m,
       ROUND(SUM(profit_usd) / 1e6, 2) AS profit_usd_m
FROM surgeries;

-- 2) Cancellation rate by department
SELECT department, COUNT(*) AS scheduled,
       SUM(status = 'Cancelled') AS cancelled,
       ROUND(100.0 * AVG(status = 'Cancelled'), 1) AS cancellation_rate_pct,
       ROUND(AVG(CASE WHEN status='Completed' THEN start_delay_min END), 1) AS avg_delay_min,
       ROUND(100.0 * AVG(CASE WHEN status='Completed' THEN complication END), 1) AS complication_rate_pct
FROM surgeries GROUP BY department ORDER BY cancellation_rate_pct DESC;

-- 3) Monthly trend: completed vs cancelled
SELECT year_month, COUNT(*) AS scheduled,
       SUM(status = 'Completed') AS completed,
       SUM(status = 'Cancelled') AS cancelled,
       ROUND(100.0 * AVG(status = 'Cancelled'), 1) AS cancellation_rate_pct
FROM surgeries GROUP BY year_month ORDER BY year_month;

-- 4) Top cancellation reasons with share and sunk cost
SELECT cancellation_reason, COUNT(*) AS cancelled_cases,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM surgeries WHERE status='Cancelled'), 1)
           AS share_of_cancellations_pct,
       ROUND(SUM(cost_usd)) AS sunk_cost_usd
FROM surgeries WHERE status = 'Cancelled'
GROUP BY cancellation_reason ORDER BY cancelled_cases DESC;

-- 5) Cancellation timing (how late cancellations happen)
SELECT cancellation_timing, COUNT(*) AS cancelled_cases,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM surgeries WHERE status='Cancelled'), 1)
           AS share_pct
FROM surgeries WHERE status = 'Cancelled'
GROUP BY cancellation_timing ORDER BY cancelled_cases DESC;

-- 6) Surgeon performance (volume, cancellation, delay, duration vs plan, quality)
SELECT surgeon_id, surgeon, department, COUNT(*) AS scheduled,
       SUM(status='Completed') AS completed,
       ROUND(100.0 * AVG(status='Cancelled'), 1) AS cancellation_rate_pct,
       ROUND(AVG(CASE WHEN status='Completed' THEN start_delay_min END), 1) AS avg_delay_min,
       ROUND(AVG(CASE WHEN status='Completed'
                      THEN actual_duration_min / planned_duration_min END), 3) AS duration_ratio,
       ROUND(100.0 * AVG(CASE WHEN status='Completed' THEN complication END), 1) AS complication_rate_pct,
       ROUND(AVG(CASE WHEN status='Completed' THEN length_of_stay_days END), 2) AS avg_los_days,
       ROUND(100.0 * AVG(CASE WHEN status='Completed' THEN readmission_30d END), 1) AS readmission_rate_pct
FROM surgeries GROUP BY surgeon_id, surgeon, department
ORDER BY scheduled DESC;

-- 7) Anesthesiologist performance
SELECT anesthesiologist_id, anesthesiologist, COUNT(*) AS scheduled,
       ROUND(100.0 * AVG(status='Cancelled'), 1) AS cancellation_rate_pct,
       ROUND(AVG(CASE WHEN status='Completed' THEN start_delay_min END), 1) AS avg_delay_min,
       ROUND(100.0 * AVG(CASE WHEN status='Completed' THEN complication END), 1) AS complication_rate_pct
FROM surgeries GROUP BY anesthesiologist_id, anesthesiologist ORDER BY scheduled DESC;

-- 8) Nursing team performance
SELECT nursing_team_id, nursing_team, COUNT(*) AS scheduled,
       ROUND(100.0 * AVG(status='Cancelled'), 1) AS cancellation_rate_pct,
       ROUND(AVG(CASE WHEN status='Completed' THEN start_delay_min END), 1) AS avg_delay_min,
       ROUND(100.0 * AVG(CASE WHEN status='Completed' THEN complication END), 1) AS complication_rate_pct
FROM surgeries GROUP BY nursing_team_id, nursing_team ORDER BY scheduled DESC;

-- 9) Operating-room utilization (occupied = actual duration + 30 min turnover;
--    available = distinct operating days in month x 12 hours)
SELECT operating_room, year_month,
       SUM(status='Completed') AS completed_cases,
       ROUND(SUM(CASE WHEN status='Completed' THEN actual_duration_min + 30 ELSE 0 END)
             / (COUNT(DISTINCT date) * 12.0 * 60), 3) AS utilization_rate
FROM surgeries GROUP BY operating_room, year_month
ORDER BY operating_room, year_month;

-- 10) Cancellation by urgency and weekday (drivers)
SELECT urgency, weekday, COUNT(*) AS scheduled,
       ROUND(100.0 * AVG(status='Cancelled'), 1) AS cancellation_rate_pct
FROM surgeries GROUP BY urgency, weekday ORDER BY urgency, cancellation_rate_pct DESC;

-- 11) Quality indicators by department (completed cases only)
SELECT department,
       ROUND(100.0 * AVG(complication), 1) AS complication_rate_pct,
       ROUND(AVG(length_of_stay_days), 2) AS avg_los_days,
       ROUND(100.0 * AVG(readmission_30d), 1) AS readmission_rate_pct,
       ROUND(AVG(start_delay_min), 1) AS avg_delay_min
FROM surgeries WHERE status = 'Completed'
GROUP BY department ORDER BY complication_rate_pct DESC;

-- 12) Financial impact of cancellations by department
SELECT department, SUM(status='Cancelled') AS cancelled,
       ROUND(SUM(CASE WHEN status='Cancelled' THEN cost_usd ELSE 0 END)) AS sunk_cost_usd,
       ROUND(SUM(profit_usd)) AS profit_usd
FROM surgeries GROUP BY department ORDER BY sunk_cost_usd DESC;
