-- Q4. Are we collecting cash on time? DSO against a 45-day policy, and receivables ageing
-- DSO for a month = receivables at month-end / revenue billed in the month x days in the month
WITH m AS (
  SELECT month, LAST_DAY(month) AS month_end, days
  FROM dim_month
  WHERE is_actual = 1
),
ar AS (
  SELECT m.month, SUM(i.amount_inr) AS receivables
  FROM m
  JOIN invoices i ON i.invoice_date <= m.month_end
                 AND (i.paid_date IS NULL OR i.paid_date > m.month_end)
  GROUP BY m.month
),
billed AS (
  SELECT m.month, SUM(i.amount_inr) AS billed
  FROM m
  JOIN invoices i ON i.invoice_date = m.month
  GROUP BY m.month
)
SELECT m.month,
       ar.receivables,
       b.billed,
       ROUND(ar.receivables / b.billed * m.days, 1) AS dso_days,
       CASE WHEN ar.receivables / b.billed * m.days > 45 THEN 'Above policy' ELSE 'Within policy' END AS dso_status
FROM m
JOIN ar ON ar.month = m.month
JOIN billed b ON b.month = m.month
ORDER BY m.month;

-- Ageing of unpaid invoices on 30 Nov 2026, by days past the due date
SELECT v.vertical,
       SUM(CASE WHEN DATEDIFF('2026-11-30', i.due_date) <= 0              THEN i.amount_inr ELSE 0 END) AS not_due,
       SUM(CASE WHEN DATEDIFF('2026-11-30', i.due_date) BETWEEN 1  AND 30 THEN i.amount_inr ELSE 0 END) AS d1_30,
       SUM(CASE WHEN DATEDIFF('2026-11-30', i.due_date) BETWEEN 31 AND 60 THEN i.amount_inr ELSE 0 END) AS d31_60,
       SUM(CASE WHEN DATEDIFF('2026-11-30', i.due_date) BETWEEN 61 AND 90 THEN i.amount_inr ELSE 0 END) AS d61_90,
       SUM(CASE WHEN DATEDIFF('2026-11-30', i.due_date) > 90               THEN i.amount_inr ELSE 0 END) AS d90_plus,
       SUM(i.amount_inr) AS total_unpaid
FROM invoices i
JOIN dim_vertical v ON v.vertical_id = i.vertical_id
WHERE i.paid_date IS NULL
GROUP BY v.vertical
ORDER BY total_unpaid DESC;
