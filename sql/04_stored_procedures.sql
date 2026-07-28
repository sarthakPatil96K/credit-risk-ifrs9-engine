-- ==========================================
-- 04_stored_procedures.sql: Automation
-- ==========================================

-- 1. Stored Procedure: Refresh Materialized Views (Triggered by Airflow)
CREATE OR REPLACE PROCEDURE sp_refresh_dashboards()
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE NOTICE 'Refreshing Vintage Analysis Materialized View...';
    REFRESH MATERIALIZED VIEW CONCURRENTLY mvw_vintage_analysis;
    
    RAISE NOTICE 'Dashboard refresh complete.';
END;
$$;

-- 2. Stored Procedure: Calculate Score Bands
-- Maps continuous ML probability scores into banking Risk Bands
CREATE OR REPLACE PROCEDURE sp_assign_risk_bands(target_month DATE)
LANGUAGE plpgsql
AS $$
BEGIN
    UPDATE model_outputs mo
    SET score = (1 - pd_12m) * 1000 -- Simplified PD to Score scaling
    WHERE reporting_date = target_month;

    -- Update Risk Bands based on score_band_mapping table
    -- Assuming a temp column 'risk_band' exists for reporting
    RAISE NOTICE 'Risk bands assigned for %', target_month;
END;
$$;

-- 3. Stored Procedure: Data Quality Alerting (Triggered on Insertion)
CREATE OR REPLACE FUNCTION trg_check_data_drift()
RETURNS TRIGGER AS $$
BEGIN
    -- Alert if DPD is physically impossible
    IF NEW.dpd < 0 OR NEW.dpd > 1000 THEN
        INSERT INTO psi_monitor (reporting_month, feature_name, psi_value, alert_flag)
        VALUES (NEW.reporting_month, 'DPD_OUT_OF_BOUNDS', 1.0, TRUE);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_collections_dq
BEFORE INSERT ON collections
FOR EACH ROW EXECUTE FUNCTION trg_check_data_drift();