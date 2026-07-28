import os
import uuid
import argparse
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_macro_data(start_date, end_date):
    print("Generating Macro Data...")
    dates = pd.date_range(start_date, end_date, freq='MS')
    n_months = len(dates)
    
    # Base economic cycle using sine wave
    time_index = np.arange(n_months)
    cycle = np.sin(time_index / 12 * np.pi) 
    
    gdp_growth = 0.03 + 0.02 * cycle + np.random.normal(0, 0.005, n_months)
    inflation = 0.04 - 0.01 * cycle + np.random.normal(0, 0.005, n_months)
    unemployment = 0.05 - 0.015 * cycle + np.random.normal(0, 0.002, n_months)
    interest_rate = 0.06 + 0.01 * cycle + np.random.normal(0, 0.002, n_months)
    
    macro_df = pd.DataFrame({
        'reporting_date': dates.date,
        'gdp_growth': gdp_growth,
        'inflation_rate': inflation,
        'unemployment_rate': unemployment,
        'interest_rate': interest_rate
    })
    return macro_df

def generate_application_and_bureau_data(n_loans, start_date, end_date):
    print(f"Generating Application & Bureau Data for {n_loans} accounts...")
    
    app_ids = [str(uuid.uuid4()) for _ in range(n_loans)]
    customer_ids = [f"CUST_{str(i).zfill(8)}" for i in range(n_loans)]
    
    # Demographics
    ages = np.random.randint(21, 60, n_loans)
    salaries = np.random.lognormal(mean=11.0, sigma=0.6, size=n_loans) # Skewed salary distribution
    employment_statuses = np.random.choice(['SALARIED', 'SELF_EMPLOYED', 'BUSINESS'], n_loans, p=[0.7, 0.2, 0.1])
    states = np.random.choice(['MH', 'KA', 'DL', 'TN', 'TS', 'WB', 'UP', 'GJ'], n_loans)
    occupations = np.random.choice(['IT', 'FINANCE', 'HEALTHCARE', 'MANUFACTURING', 'RETAIL', 'OTHER'], n_loans)
    
    # Dates
    start_ts = pd.Timestamp(start_date).value // 10**9
    end_ts = pd.Timestamp(end_date).value // 10**9
    app_timestamps = np.random.randint(start_ts, end_ts, n_loans)
    app_dates = pd.to_datetime(app_timestamps, unit='s').date
    
    app_df = pd.DataFrame({
        'app_id': app_ids,
        'customer_id': customer_ids,
        'app_date': app_dates,
        'age': ages,
        'salary': salaries,
        'employment_status': employment_statuses,
        'state': states,
        'occupation': occupations
    })
    
    # Bureau Data
    # Correlate bureau score with age and salary for ML realism
    bureau_base = 600 + (ages - 20) * 2 + (np.log(salaries) - 10) * 15
    bureau_scores = bureau_base + np.random.normal(0, 40, n_loans)
    bureau_scores = np.clip(bureau_scores, 300, 900).astype(int)
    
    active_loans = np.random.poisson(lam=1.5, size=n_loans)
    credit_util = np.random.uniform(0.1, 0.9, n_loans)
    inquiries_6m = np.random.poisson(lam=1.0, size=n_loans)
    
    bureau_df = pd.DataFrame({
        'bureau_id': [str(uuid.uuid4()) for _ in range(n_loans)],
        'customer_id': customer_ids,
        'pull_date': app_dates,
        'bureau_score': bureau_scores,
        'active_loans': active_loans,
        'credit_utilization': credit_util,
        'inquiries_6m': inquiries_6m
    })
    
    return app_df, bureau_df

def generate_loan_data(app_df, bureau_df):
    print("Generating Loan Master...")
    n_loans = len(app_df)
    
    loan_ids = [f"LN_{str(i).zfill(8)}" for i in range(n_loans)]
    
    # Loan amount correlated with salary
    loan_amounts = app_df['salary'] * np.random.uniform(1.0, 5.0, n_loans)
    loan_amounts = np.round(loan_amounts / 1000) * 1000 # Round to nearest 1k
    
    # ROI correlated inversely with bureau score
    roi_base = 0.18 - (bureau_df['bureau_score'] - 300) / 600 * 0.08
    rois = roi_base + np.random.normal(0, 0.01, n_loans)
    rois = np.clip(rois, 0.08, 0.24)
    
    tenures = np.random.choice([12, 24, 36, 48, 60], n_loans)
    
    disbursement_dates = app_df['app_date'] + pd.to_timedelta(np.random.randint(2, 10, n_loans), unit='D')
    maturity_dates = pd.to_datetime(disbursement_dates) + pd.to_timedelta(tenures * 30, unit='D')
    
    loan_df = pd.DataFrame({
        'loan_id': loan_ids,
        'customer_id': app_df['customer_id'],
        'app_id': app_df['app_id'],
        'loan_amount': loan_amounts,
        'roi': rois,
        'tenure': tenures,
        'disbursement_date': disbursement_dates,
        'maturity_date': maturity_dates.dt.date,
        'loan_status': 'ACTIVE'
    })
    
    return loan_df

def generate_collections_and_repayment(loan_df, bureau_df, macro_df):
    print("Generating Repayment Schedules & Collections (Vectorized)...")
    
    # Calculate inherent risk using Logistic function
    # Lower bureau score, higher loan-to-salary, younger age -> higher risk
    risk_score = (750 - bureau_df['bureau_score']) * 0.05 + \
                 (loan_df['loan_amount'] / bureau_df['active_loans'].replace(0, 1)) * 0.00001
                 
    prob_default = 1 / (1 + np.exp(-(-3 + risk_score)))
    
    # Determine if loan defaults, and when
    is_default = np.random.binomial(1, prob_default.values)
    default_month_idx = np.random.randint(3, loan_df['tenure'].values + 1)
    
    # For a scaled down sample, we'll only generate the latest collection record to represent portfolio state
    # In full scale (2M), this requires PySpark or Dask. For now, simulate current state
    
    np.random.seed(42)
    latest_dpd = np.zeros(len(loan_df), dtype=int)
    collection_status = np.array(['REGULAR'] * len(loan_df), dtype=object)
    
    # Assign DPDs based on default flag
    default_mask = is_default == 1
    latest_dpd[default_mask] = np.random.randint(1, 150, default_mask.sum())
    
    collection_status[latest_dpd == 0] = 'CLEAN'
    collection_status[(latest_dpd > 0) & (latest_dpd <= 30)] = 'SMA-0'
    collection_status[(latest_dpd > 30) & (latest_dpd <= 60)] = 'SMA-1'
    collection_status[(latest_dpd > 60) & (latest_dpd <= 90)] = 'SMA-2'
    collection_status[latest_dpd > 90] = 'NPA'
    
    # Update loan status
    loan_df.loc[latest_dpd > 90, 'loan_status'] = 'NPA'
    
    collections_df = pd.DataFrame({
        'collection_id': [str(uuid.uuid4()) for _ in range(len(loan_df))],
        'loan_id': loan_df['loan_id'],
        'reporting_month': datetime.today().replace(day=1).date(),
        'dpd': latest_dpd,
        'collection_status': collection_status,
        'amount_paid': np.where(latest_dpd == 0, loan_df['loan_amount'] * (loan_df['roi']/12), 0) # Simplified EMI
    })
    
    return collections_df, loan_df

def main():
    parser = argparse.ArgumentParser(description="Credit Risk Synthetic Data Generator")
    parser.add_argument('--n_loans', type=int, default=1000, help="Number of loans to generate")
    parser.add_argument('--output_dir', type=str, default="data", help="Output directory")
    args = parser.parse_args()
    
    os.makedirs(args.output_dir, exist_ok=True)
    
    start_date = '2019-01-01'
    end_date = '2024-01-01'
    
    macro_df = generate_macro_data(start_date, end_date)
    macro_df.to_csv(f"{args.output_dir}/macro_data.csv", index=False)
    
    app_df, bureau_df = generate_application_and_bureau_data(args.n_loans, start_date, end_date)
    app_df.to_csv(f"{args.output_dir}/application_data.csv", index=False)
    bureau_df.to_csv(f"{args.output_dir}/bureau_pull_history.csv", index=False)
    
    loan_df = generate_loan_data(app_df, bureau_df)
    
    collections_df, loan_df = generate_collections_and_repayment(loan_df, bureau_df, macro_df)
    loan_df.to_csv(f"{args.output_dir}/loan_master.csv", index=False)
    collections_df.to_csv(f"{args.output_dir}/collections_snapshot.csv", index=False)
    
    print(f"\nPipeline execution complete! Data saved to {args.output_dir}/")

if __name__ == "__main__":
    main()
