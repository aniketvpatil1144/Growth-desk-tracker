-- Q1. Which verticals are on track against target, year to date (Apr-Nov 2026)?
-- RAG rule: Green >= 98% of target, Amber 90-98%, Red below 90%
WITH actual AS (
  SELECT l.vertical_id, SUM(r.actual_inr) AS actual_inr
  FROM revenue_actuals r
  JOIN engagement_lines l ON l.line_id = r.line_id
  WHERE r.month BETWEEN '2026-04-01' AND '2026-11-01'
  GROUP BY l.vertical_id
),
target AS (
  SELECT vertical_id, SUM(target_inr) AS target_inr
  FROM targets
  WHERE month BETWEEN '2026-04-01' AND '2026-11-01'
  GROUP BY vertical_id
)
SELECT v.vertical,
       t.target_inr,
       a.actual_inr,
       ROUND(100 * a.actual_inr / t.target_inr, 1) AS achievement_pct,
       a.actual_inr - t.target_inr                 AS gap_inr,
       CASE WHEN a.actual_inr >= 0.98 * t.target_inr THEN 'Green'
            WHEN a.actual_inr >= 0.90 * t.target_inr THEN 'Amber'
            ELSE 'Red' END                          AS rag_status
FROM dim_vertical v
JOIN target t ON t.vertical_id = v.vertical_id
JOIN actual a ON a.vertical_id = v.vertical_id
ORDER BY achievement_pct DESC;

-- Same view by client type: EE (existing), EN (cross-sell), NN (new clients)
SELECT t.category,
       SUM(t.target_inr) AS target_inr,
       (SELECT SUM(r.actual_inr) FROM revenue_actuals r JOIN engagement_lines l ON l.line_id = r.line_id
         WHERE l.category = t.category) AS actual_inr,
       ROUND(100 * (SELECT SUM(r.actual_inr) FROM revenue_actuals r JOIN engagement_lines l ON l.line_id = r.line_id
                    WHERE l.category = t.category) / SUM(t.target_inr), 1) AS achievement_pct
FROM targets t
WHERE t.month BETWEEN '2026-04-01' AND '2026-11-01'
GROUP BY t.category
ORDER BY achievement_pct;
