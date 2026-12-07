# Growth Desk: Revenue, Forecast & DSO Tracker (SQL + Power BI)

A monthly revenue tracker for a sample digital agency with **6 service verticals** (performance marketing, marketplace management, creative, SEO, influencer and analytics) and **48 brand clients**. It covers targets with RAG status, the monthly forecast cycle and its accuracy, the full-year outlook, collections (DSO) and gross margin by vertical.

> **Demo project:** all data here is made-up sample data that I generated to show my approach. Client names are generic ("Skincare brand A") and no real business is represented.

🔗 **Live 7-page interactive tracker:** https://aniketvpatil1144.github.io/#growth

---

## Business questions

| # | Question | Answer from the data (FY 2026-27, Apr–Nov actuals) |
|---|----------|------------------|
| 1 | Which verticals are on track against target? | The agency is at **94.5%** (₹16.03 Cr of ₹16.96 Cr). Performance Marketing (102.6%) and Analytics & Tech (99.3%) are green; Influencer Marketing (80.3%) and SEO & Content (82.6%) are red |
| 2 | Where is the gap coming from? | New clients (NN) are at only **79.6%** of target, while cross-sell to existing clients (EN) is at 111.9% |
| 3 | How good is the monthly forecast? | Accuracy rose from **89.8% in April to 97.1% in September**; every month was over-forecast, most in Oct–Nov (festive optimism) |
| 4 | Will we hit the full-year target? | Outlook is **₹25.51 Cr, 96.4%** of the ₹26.46 Cr target, using each proposal's win probability. About ₹95 L is still missing |
| 5 | Are we collecting cash on time? | DSO was 34–39 days until September, then broke the 45-day policy: **48.6 in October, 50.0 in November** |
| 6 | Which verticals make money? | Gross margin is 41.0% in Performance Marketing but only **8.8% in Creative Studio**, which has the most people per rupee of revenue |
| 7 | How concentrated is revenue? | The top 10 clients bring **40.1%** of revenue; no single client is above 5.1% |

## Dataset (`data/`)

| File | Rows | Description |
|------|-----:|-------------|
| `dim_vertical.csv` | 6 | Verticals and their leads |
| `dim_client.csv` | 48 | Clients, industry, city, client since |
| `dim_month.csv` | 12 | FY 2026-27 calendar (Apr 2026 – Mar 2027) |
| `engagement_lines.csv` | 91 | One row per client service: scope, Retainer / Project / One-time, EE / EN / NN, Active / Ended / Proposal |
| `revenue_actuals.csv` | 518 | Monthly revenue per line, Apr–Nov 2026 |
| `targets.csv` | 216 | Annual plan by month, vertical and client type |
| `forecast_snapshots.csv` | 2,465 | Every monthly forecast cycle (Mar–Nov) forecasting the next 4 months per line |
| `forecast_submissions.csv` | 48 | When each vertical submitted its forecast (due on the 25th) |
| `invoices.csv` | 671 | Invoices billed on the 1st with 30-day terms, and when they were paid |
| `pnl_monthly.csv` | 72 | Headcount, people cost and other direct cost by vertical and month |

**Client type:** EE = existing client, existing service · EN = existing client, new service (cross-sell) · NN = new client.

`generate_data.py` rebuilds every file from a fixed seed: `python generate_data.py data`.

## SQL (MySQL 8)

| File | What it shows |
|------|---------------|
| `sql/01_schema_and_load.sql` | Tables, keys and CSV load |
| `sql/02_achievement_by_vertical.sql` | Actual vs target with a `CASE` RAG rule, by vertical and by client type |
| `sql/03_forecast_accuracy.sql` | 1-month-ahead accuracy and bias, 3-month rolling `AVG() OVER`, on-time submissions |
| `sql/04_full_year_outlook.sql` | Actuals + latest forecast + probability-weighted pipeline vs FY target |
| `sql/05_dso_and_ageing.sql` | Month-end receivables, DSO vs 45-day policy, ageing buckets |
| `sql/06_client_concentration.sql` | `RANK()` and running `SUM() OVER` for a Pareto of clients |
| `sql/07_gross_margin_by_vertical.sql` | Revenue, direct costs, gross margin % and revenue per head |

## Power BI

**Data model (star schema)**

```
                 dim_month
                     │
dim_client ── engagement_lines ── dim_vertical
                     │                 │
   revenue_actuals · forecast_snapshots · invoices      targets · pnl_monthly · forecast_submissions
```

`powerbi/dax_measures.dax` has the measures: Achievement %, RAG Status, FY Outlook (with win-rate and price-rise what-if parameters), Forecast Accuracy %, Forecast Bias %, DSO Days, Overdue, Gross Margin % and Top 10 Client Share. `powerbi/theme.json` is the navy and gold report theme.

**Report pages** (live at https://aniketvpatil1144.github.io/#growth)

1. **Overview**: KPI cards, actual vs forecast vs target by month, achievement by vertical, revenue by client type, engagement type and top clients
2. **Verticals**: RAG scorecard, achievement heatmap by month, revenue by vertical
3. **Clients**: Pareto, cross-sell (services per client), client list with search and sort
4. **Forecast & outlook**: target-to-outlook bridge with what-if sliders, accuracy and bias, submission heatmap, proposal pipeline
5. **Collections (DSO)**: DSO trend vs policy, ageing by vertical, overdue clients with next action, what-if collection slider
6. **P&L**: revenue split into people cost, other cost and margin, revenue vs GM % bubble chart, P&L table
7. **Data**: every engagement line with search, sort and paging

Filters for period, vertical and client type apply across pages, and clicking a bar or a row filters the report.

---

Built by **Aniket Patil**, Senior Data Analyst · [Portfolio](https://aniketvpatil1144.github.io) · [LinkedIn](https://www.linkedin.com/in/aniket-v-patil)
