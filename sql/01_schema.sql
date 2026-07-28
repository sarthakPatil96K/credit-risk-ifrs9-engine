-- ==========================================
-- 01_schema.sql
-- ==========================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. application_data
CREATE TABLE application_data (
    app_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id VARCHAR(50) NOT NULL,
    app_date DATE NOT NULL,
    age INT,
    salary NUMERIC(15, 2),
    employment_status VARCHAR(50),
    state VARCHAR(50),
    occupation VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. loan_master
CREATE TABLE loan_master (
    loan_id VARCHAR(50) PRIMARY KEY,
    customer_id VARCHAR(50) NOT NULL,
    app_id UUID REFERENCES application_data(app_id),
    loan_amount NUMERIC(15, 2) NOT NULL,
    roi NUMERIC(5, 4) NOT NULL, -- Rate of Interest
    tenure INT NOT NULL, -- In months
    disbursement_date DATE NOT NULL,
    maturity_date DATE NOT NULL,
    loan_status VARCHAR(20) DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. repayment_schedule
CREATE TABLE repayment_schedule (
    schedule_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id VARCHAR(50) REFERENCES loan_master(loan_id),
    due_date DATE NOT NULL,
    emi_amount NUMERIC(15, 2) NOT NULL,
    principal_comp NUMERIC(15, 2) NOT NULL,
    interest_comp NUMERIC(15, 2) NOT NULL,
    outstanding_principal NUMERIC(15, 2) NOT NULL
);

-- 4. collections
CREATE TABLE collections (
    collection_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id VARCHAR(50) REFERENCES loan_master(loan_id),
    payment_date DATE,
    amount_paid NUMERIC(15, 2),
    dpd INT DEFAULT 0, -- Days Past Due
    collection_status VARCHAR(50),
    settlement_flag BOOLEAN DEFAULT FALSE,
    recovery_amount NUMERIC(15, 2) DEFAULT 0.00,
    reporting_month DATE NOT NULL
);

-- 5. bureau_pull_history
CREATE TABLE bureau_pull_history (
    bureau_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    customer_id VARCHAR(50) NOT NULL,
    pull_date DATE NOT NULL,
    bureau_score INT,
    active_loans INT,
    credit_utilization NUMERIC(5, 4),
    inquiries_6m INT
);

-- 6. macro_data
CREATE TABLE macro_data (
    reporting_date DATE PRIMARY KEY,
    gdp_growth NUMERIC(5, 4),
    inflation_rate NUMERIC(5, 4),
    unemployment_rate NUMERIC(5, 4),
    interest_rate NUMERIC(5, 4)
);

-- 7. model_outputs (PD Predictions)
CREATE TABLE model_outputs (
    prediction_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id VARCHAR(50) REFERENCES loan_master(loan_id),
    reporting_date DATE NOT NULL,
    pd_12m NUMERIC(7, 6) NOT NULL,
    pd_lifetime NUMERIC(7, 6) NOT NULL,
    score INT NOT NULL,
    stage INT NOT NULL CHECK (stage IN (1, 2, 3)),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. ecl_results
CREATE TABLE ecl_results (
    ecl_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id VARCHAR(50) REFERENCES loan_master(loan_id),
    reporting_date DATE NOT NULL,
    stage INT NOT NULL,
    ead NUMERIC(15, 2) NOT NULL, -- Exposure at Default
    lgd NUMERIC(7, 6) NOT NULL,  -- Loss Given Default
    pd NUMERIC(7, 6) NOT NULL,   -- Probability of Default applied
    discount_factor NUMERIC(7, 6) NOT NULL,
    ecl_amount NUMERIC(15, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. score_band_mapping
CREATE TABLE score_band_mapping (
    band_id SERIAL PRIMARY KEY,
    risk_band VARCHAR(10) NOT NULL,
    min_score INT NOT NULL,
    max_score INT NOT NULL,
    approval_logic VARCHAR(20)
);

-- 10. psi_monitor
CREATE TABLE psi_monitor (
    monitor_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    reporting_month DATE NOT NULL,
    feature_name VARCHAR(100) NOT NULL,
    psi_value NUMERIC(7, 6) NOT NULL,
    alert_flag BOOLEAN DEFAULT FALSE,
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ==========================================
-- Indexes for Performance
-- ==========================================
CREATE INDEX idx_loan_customer ON loan_master(customer_id);
CREATE INDEX idx_collections_loan_date ON collections(loan_id, reporting_month);
CREATE INDEX idx_repayment_loan ON repayment_schedule(loan_id);
CREATE INDEX idx_bureau_customer ON bureau_pull_history(customer_id);
CREATE INDEX idx_ecl_reporting ON ecl_results(reporting_date, stage);
CREATE INDEX idx_model_outputs_date ON model_outputs(reporting_date);

-- ==========================================
-- Triggers and Functions
-- ==========================================
-- Automatically update modified_at timestamp
CREATE OR REPLACE FUNCTION update_modified_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- ==========================================
-- Core Views
-- ==========================================
-- View: Active Portfolio Summary
CREATE OR REPLACE VIEW vw_active_portfolio AS
SELECT 
    lm.loan_id,
    lm.customer_id,
    lm.loan_amount,
    lm.roi,
    lm.disbursement_date,
    c.dpd,
    CASE 
        WHEN c.dpd = 0 THEN 'Current'
        WHEN c.dpd BETWEEN 1 AND 30 THEN 'SMA-0'
        WHEN c.dpd BETWEEN 31 AND 60 THEN 'SMA-1'
        WHEN c.dpd BETWEEN 61 AND 90 THEN 'SMA-2'
        ELSE 'NPA'
    END AS asset_classification
FROM loan_master lm
LEFT JOIN (
    SELECT loan_id, dpd,
           ROW_NUMBER() OVER(PARTITION BY loan_id ORDER BY reporting_month DESC) as rn
    FROM collections
) c ON lm.loan_id = c.loan_id AND c.rn = 1
WHERE lm.loan_status = 'ACTIVE';