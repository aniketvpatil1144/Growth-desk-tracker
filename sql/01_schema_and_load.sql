-- Growth Desk: Revenue, Forecast & DSO Tracker: schema and data load (MySQL 8)
-- Made-up sample data: 6 verticals, 48 clients, 91 engagement lines, FY 2026-27 (Apr 2026 - Mar 2027)

CREATE DATABASE IF NOT EXISTS growth_desk;
USE growth_desk;

CREATE TABLE dim_vertical (
  vertical_id    VARCHAR(4)  PRIMARY KEY,
  vertical       VARCHAR(40) NOT NULL,
  vertical_lead  VARCHAR(20)
);

CREATE TABLE dim_client (
  client_id     VARCHAR(4)  PRIMARY KEY,
  client        VARCHAR(40) NOT NULL,
  industry      VARCHAR(20),
  city          VARCHAR(20),
  client_since  DATE
);

CREATE TABLE dim_month (
  month        DATE PRIMARY KEY,          -- first day of the month
  month_label  VARCHAR(10),
  fy           VARCHAR(10),
  fy_month_no  INT,
  quarter      VARCHAR(2),
  days         INT,
  is_actual    TINYINT                    -- 1 = month has actuals (Apr-Nov 2026)
);

-- One row per client service (a scope of work in one vertical)
CREATE TABLE engagement_lines (
  line_id          VARCHAR(5) PRIMARY KEY,
  client_id        VARCHAR(4) NOT NULL REFERENCES dim_client(client_id),
  vertical_id      VARCHAR(4) NOT NULL REFERENCES dim_vertical(vertical_id),
  scope            VARCHAR(60),
  engagement_type  VARCHAR(10),           -- Retainer, Project, One-time
  category         CHAR(2),               -- EE existing client + service, EN existing client new service, NN new client
  stage            VARCHAR(10),           -- Active, Ended, Proposal
  start_month      DATE,
  end_month        DATE,
  win_probability  DECIMAL(4,2)           -- proposals only
);

CREATE TABLE revenue_actuals (
  month       DATE       NOT NULL,
  line_id     VARCHAR(5) NOT NULL REFERENCES engagement_lines(line_id),
  actual_inr  BIGINT     NOT NULL,
  PRIMARY KEY (month, line_id)
);

CREATE TABLE targets (
  month        DATE       NOT NULL,
  vertical_id  VARCHAR(4) NOT NULL,
  category     CHAR(2)    NOT NULL,
  target_inr   BIGINT     NOT NULL,
  PRIMARY KEY (month, vertical_id, category)
);

-- Every monthly forecast cycle forecasts the next 4 months for every line
CREATE TABLE forecast_snapshots (
  cycle_month     DATE       NOT NULL,
  line_id         VARCHAR(5) NOT NULL,
  forecast_month  DATE       NOT NULL,
  horizon_months  INT        NOT NULL,
  stage           VARCHAR(10),
  forecast_inr    BIGINT     NOT NULL,
  PRIMARY KEY (cycle_month, line_id, forecast_month)
);

CREATE TABLE forecast_submissions (
  cycle_month   DATE       NOT NULL,
  vertical_id   VARCHAR(4) NOT NULL,
  due_date      DATE,
  submitted_on  DATE,
  approved_on   DATE,
  status        VARCHAR(10),
  PRIMARY KEY (cycle_month, vertical_id)
);

-- Retainers are billed in advance on the 1st with 30-day terms
CREATE TABLE invoices (
  invoice_id    VARCHAR(10) PRIMARY KEY,
  line_id       VARCHAR(5)  NOT NULL,
  client_id     VARCHAR(4)  NOT NULL,
  vertical_id   VARCHAR(4)  NOT NULL,
  invoice_date  DATE        NOT NULL,
  due_date      DATE        NOT NULL,
  amount_inr    BIGINT      NOT NULL,
  paid_date     DATE        NULL,         -- empty = still unpaid on 30 Nov 2026
  status        VARCHAR(10)
);

CREATE TABLE pnl_monthly (
  month                  DATE       NOT NULL,
  vertical_id            VARCHAR(4) NOT NULL,
  basis                  VARCHAR(6),   -- Actual or Plan
  headcount              INT,
  revenue_inr            BIGINT,
  people_cost_inr        BIGINT,
  other_direct_cost_inr  BIGINT,
  PRIMARY KEY (month, vertical_id)
);

-- Load the CSV files (run from the repo folder; needs local_infile = 1)
LOAD DATA LOCAL INFILE 'data/dim_vertical.csv'  INTO TABLE dim_vertical  FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/dim_client.csv'    INTO TABLE dim_client    FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/dim_month.csv'     INTO TABLE dim_month     FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/engagement_lines.csv' INTO TABLE engagement_lines FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"' IGNORE 1 LINES
  (line_id, client_id, vertical_id, scope, engagement_type, category, stage, start_month, end_month, @p)
  SET win_probability = NULLIF(@p, '');
LOAD DATA LOCAL INFILE 'data/revenue_actuals.csv'  INTO TABLE revenue_actuals  FIELDS TERMINATED BY ',' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/targets.csv'          INTO TABLE targets          FIELDS TERMINATED BY ',' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/forecast_snapshots.csv'   INTO TABLE forecast_snapshots   FIELDS TERMINATED BY ',' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/forecast_submissions.csv' INTO TABLE forecast_submissions FIELDS TERMINATED BY ',' IGNORE 1 LINES;
LOAD DATA LOCAL INFILE 'data/invoices.csv' INTO TABLE invoices FIELDS TERMINATED BY ',' IGNORE 1 LINES
  (invoice_id, line_id, client_id, vertical_id, invoice_date, due_date, amount_inr, @paid, status)
  SET paid_date = NULLIF(@paid, '');
LOAD DATA LOCAL INFILE 'data/pnl_monthly.csv' INTO TABLE pnl_monthly FIELDS TERMINATED BY ',' IGNORE 1 LINES;
