-- Q6. Which verticals make money after direct costs (Apr-Nov 2026 actuals)?
SELECT v.vertical,
       SUM(p.revenue_inr)                                              AS revenue_inr,
       SUM(p.people_cost_inr)                                          AS people_cost_inr,
       SUM(p.other_direct_cost_inr)                                    AS other_direct_cost_inr,
       SUM(p.revenue_inr - p.people_cost_inr - p.other_direct_cost_inr) AS gross_margin_inr,
       ROUND(100 * SUM(p.revenue_inr - p.people_cost_inr - p.other_direct_cost_inr) / SUM(p.revenue_inr), 1) AS gm_pct,
       ROUND(AVG(p.headcount), 1)                                      AS avg_headcount,
       ROUND(SUM(p.revenue_inr) / SUM(p.headcount))                    AS revenue_per_head_month
FROM pnl_monthly p
JOIN dim_vertical v ON v.vertical_id = p.vertical_id
WHERE p.basis = 'Actual'
GROUP BY v.vertical
ORDER BY gm_pct DESC;
