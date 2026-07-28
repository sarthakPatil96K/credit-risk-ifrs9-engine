import pytest
import pandas as pd
from services.ecl_engine import IFRS9ECLCalculator

@pytest.fixture
def sample_portfolio():
    return pd.DataFrame([
        {'loan_id': 'L1', 'outstanding_balance': 10000, 'roi': 0.12, 'remaining_tenure': 12, 'current_pd': 0.02, 'origination_pd': 0.02, 'dpd': 0},
        {'loan_id': 'L2', 'outstanding_balance': 20000, 'roi': 0.15, 'remaining_tenure': 24, 'current_pd': 0.08, 'origination_pd': 0.02, 'dpd': 45}, # SICR
        {'loan_id': 'L3', 'outstanding_balance': 5000,  'roi': 0.18, 'remaining_tenure': 6,  'current_pd': 1.00, 'origination_pd': 0.05, 'dpd': 120} # Default
    ])

def test_stage_determination(sample_portfolio):
    engine = IFRS9ECLCalculator()
    staged_df = engine.determine_stage(sample_portfolio)
    
    assert staged_df.loc[staged_df['loan_id'] == 'L1', 'stage'].iloc[0] == 1
    assert staged_df.loc[staged_df['loan_id'] == 'L2', 'stage'].iloc[0] == 2
    assert staged_df.loc[staged_df['loan_id'] == 'L3', 'stage'].iloc[0] == 3

def test_ecl_calculation(sample_portfolio):
    engine = IFRS9ECLCalculator(base_lgd=0.50)
    ecl_df = engine.calculate_ecl(sample_portfolio)
    
    # L3 is Stage 3 (100% PD). ECL should be 1.0 * 0.50 * 5000 = 2500
    l3_ecl = ecl_df[ecl_df['loan_id'] == 'L3']['ecl_amount'].iloc[0]
    assert l3_ecl == 2500.0
