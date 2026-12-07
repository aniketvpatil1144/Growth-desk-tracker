-- Q5. How dependent is the agency on its biggest clients?
WITH client_rev AS (
  SELECT c.client, c.industry, SUM(r.actual_inr) AS revenue_inr,
         COUNT(DISTINCT l.vertical_id) AS services
  FROM revenue_actuals r
  JOIN engagement_lines l ON l.line_id = r.line_id
  JOIN dim_client c       ON c.client_id = l.client_id
  GROUP BY c.client, c.industry
)
SELECT RANK() OVER (ORDER BY revenue_inr DESC) AS rnk,
       client, industry, services, revenue_inr,
       ROUND(100 * revenue_inr / SUM(revenue_inr) OVER (), 1) AS share_pct,
       ROUND(100 * SUM(revenue_inr) OVER (ORDER BY revenue_inr DESC ROWS UNBOUNDED PRECEDING)
                 / SUM(revenue_inr) OVER (), 1)               AS cumulative_share_pct
FROM client_rev
ORDER BY revenue_inr DESC
LIMIT 15;
