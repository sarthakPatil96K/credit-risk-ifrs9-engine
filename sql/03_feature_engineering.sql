-- ==========================================
-- 03_feature_engineering.sql: ML Pipeline
-- ==========================================

-- Extracting complex ML features using Window Functions and Joins
CREATE OR REPLACE VIEW vw_ml_feature_store AS
WITH customer_bureau AS (
    SELECT 
        customer_id,
        bureau_score,
        active_loans,
        credit_utilization,
        inquiries_6m,
        -- Rolling average of credit utilization over previous bureau pulls
        AVG(credit_utilization) OVER (
            PARTITION BY customer_id 
            ORDER BY pull_date 
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ) AS rolling_utilization_avg
    FROM bureau_pull_history
),
repayment_behavior AS (
    SELECT 
        loan_id,
        MAX(dpd) AS max_dpd_historical,
        AVG(dpd) AS avg_dpd_historical,
        COUNT(CASE WHEN dpd > 30 THEN 1 END) AS count_30_plus_dpd,
        -- Recursive flag if they ever hit 90+ DPD
        MAX(CASE WHEN dpd > 90 THEN 1 ELSE 0 END) AS has_ever_defaulted
    FROM collections
    GROUP BY loan_id
)
SELECT 
    a.app_id,
    lm.loan_id,
    a.customer_id,
    a.age,
    a.salary,
    a.employment_status,
    lm.loan_amount,
    lm.roi,
    lm.tenure,
    cb.bureau_score,
    cb.active_loans,
    cb.credit_utilization,
    cb.rolling_utilization_avg,
    cb.inquiries_6m,
    COALESCE(rb.max_dpd_historical, 0) AS max_dpd,
    COALESCE(rb.count_30_plus_dpd, 0) AS count_30_plus_dpd,
    COALESCE(rb.has_ever_defaulted, 0) AS target_variable -- Used for PD Model Training
FROM application_data a
JOIN loan_master lm ON a.app_id = lm.app_id
LEFT JOIN customer_bureau cb ON a.customer_id = cb.customer_id
LEFT JOIN repayment_behavior rb ON lm.loan_id = rb.loan_id;