-- Q3. Will the agency hit its full-year target?
-- Outlook = actuals to Nov + latest forecast (Nov cycle) for Dec-Mar + proposals weighted by win probability
WITH ytd AS (
  SELECT SUM(actual_inr) AS ytd_actual FROM revenue_actuals
),
latest AS (
  SELECT SUM(CASE WHEN s.stage = 'Active'   THEN s.forecast_inr ELSE 0 END)                     AS committed_forecast,
         SUM(CASE WHEN s.stage = 'Proposal' THEN s.forecast_inr ELSE 0 END)                     AS pipeline_total,
         SUM(CASE WHEN s.stage = 'Proposal' THEN s.forecast_inr * l.win_probability ELSE 0 END) AS pipeline_weighted
  FROM forecast_snapshots s
  JOIN engagement_lines l ON l.line_id = s.line_id
  WHERE s.cycle_month = '2026-11-01'
),
tgt AS (
  SELECT SUM(target_inr) AS fy_target FROM targets
)
SELECT t.fy_target,
       y.ytd_actual,
       l.committed_forecast,
       l.pipeline_total,
       ROUND(l.pipeline_weighted)                                          AS pipeline_weighted,
       ROUND(y.ytd_actual + l.committed_forecast + l.pipeline_weighted)    AS fy_outlook,
       ROUND(100 * (y.ytd_actual + l.committed_forecast + l.pipeline_weighted) / t.fy_target, 1) AS outlook_pct,
       ROUND(t.fy_target - (y.ytd_actual + l.committed_forecast + l.pipeline_weighted))          AS gap_to_target
FROM ytd y CROSS JOIN latest l CROSS JOIN tgt t;
