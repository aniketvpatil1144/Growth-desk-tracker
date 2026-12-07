-- Q2. How accurate is the monthly forecast, and is it biased?
-- Compares the forecast made one month ahead (horizon 1) with the actual
WITH fc AS (
  SELECT forecast_month AS month, SUM(forecast_inr) AS forecast_inr
  FROM forecast_snapshots
  WHERE horizon_months = 1 AND stage = 'Active'
  GROUP BY forecast_month
),
act AS (
  SELECT month, SUM(actual_inr) AS actual_inr
  FROM revenue_actuals
  GROUP BY month
)
SELECT a.month,
       f.forecast_inr,
       a.actual_inr,
       ROUND(100 * (1 - ABS(f.forecast_inr - a.actual_inr) / a.actual_inr), 1) AS accuracy_pct,
       ROUND(100 * (f.forecast_inr - a.actual_inr) / a.actual_inr, 1)          AS bias_pct,   -- + = over-forecast
       ROUND(AVG(100 * (1 - ABS(f.forecast_inr - a.actual_inr) / a.actual_inr))
             OVER (ORDER BY a.month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS accuracy_3m_avg
FROM act a
JOIN fc f ON f.month = a.month
ORDER BY a.month;

-- Did each vertical submit its forecast by the 25th?
SELECT v.vertical,
       SUM(s.status = 'On time') AS on_time,
       COUNT(*)                  AS cycles,
       ROUND(100 * SUM(s.status = 'On time') / COUNT(*), 0) AS on_time_pct
FROM forecast_submissions s
JOIN dim_vertical v ON v.vertical_id = s.vertical_id
GROUP BY v.vertical
ORDER BY on_time_pct;
