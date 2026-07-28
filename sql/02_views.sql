-- ==========================================
-- 02_views.sql: Portfolio Analytics & Vintage
-- ==========================================

-- 1. Materialized View: Vintage Analysis (Default Rates by MOB)
-- Tracks the performance of loan origination cohorts over time.
CREATE MATERIALIZED VIEW mvw_vintage_analysis AS
WITH cohort_data AS (
    SELECT 
        lm.loan_id,
        TO_CHAR(lm.disbursement_date, 'YYYY-MM') AS origination_month,
        c.reporting_month,
        c.dpd,
        -- Calculate Month On Books (MOB)
        (EXTRACT(YEAR FROM AGE(c.reporting_month, lm.disbursement_date)) * 12 + 
         EXTRACT(MONTH FROM AGE(c.reporting_month, lm.disbursement_date))) AS mob
    FROM loan_master lm
    JOIN collections c ON lm.loan_id = c.loan_id
),
default_flags AS (
    SELECT 
        origination_month,
        mob,
        COUNT(loan_id) AS total_active_loans,
        SUM(CASE WHEN dpd > 90 THEN 1 ELSE 0 END) AS default_count
    FROM cohort_data
    GROUP BY origination_month, mob
)
SELECT 
    origination_month,
    mob,
    total_active_loans,
    default_count,
    ROUND((default_count::NUMERIC / NULLIF(total_active_loans, 0)) * 100, 2) AS default_rate_pct
FROM default_flags
WHERE mob >= 0;

CREATE UNIQUE INDEX idx_vintage_orig_mob ON mvw_vintage_analysis(origination_month, mob);

-- 2. View: IFRS 9 Stage Migration Matrix
-- Compares Stage distribution MoM (Month-over-Month)
CREATE OR REPLACE VIEW vw_stage_migration AS
WITH current_month AS (
    SELECT loan_id, stage, reporting_date
    FROM model_outputs
    WHERE reporting_date = (SELECT MAX(reporting_date) FROM model_outputs)
),
previous_month AS (
    SELECT loan_id, stage, reporting_date
    FROM model_outputs
    WHERE reporting_date = (SELECT MAX(reporting_date) - INTERVAL '1 month' FROM model_outputs)
)
SELECT 
    COALESCE(p.stage, 1) AS previous_stage,
    COALESCE(c.stage, 1) AS current_stage,
    COUNT(c.loan_id) AS account_count
FROM current_month c
LEFT JOIN previous_month p ON c.loan_id = p.loan_id
GROUP BY p.stage, c.stage
ORDER BY p.stage, c.stage;

-- 3. View: Portfolio ECL Summary Dashboard Feed
CREATE OR REPLACE VIEW vw_portfolio_ecl_summary AS
SELECT 
    reporting_date,
    stage,
    COUNT(loan_id) AS total_accounts,
    SUM(ead) AS total_ead,
    AVG(pd) AS average_pd,
    AVG(lgd) AS average_lgd,
    SUM(ecl_amount) AS total_ecl,
    ROUND((SUM(ecl_amount) / NULLIF(SUM(ead), 0)) * 100, 4) AS ecl_coverage_ratio
FROM ecl_results
GROUP BY reporting_date, stage;