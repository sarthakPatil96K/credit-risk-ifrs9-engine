import pytest
import pandas as pd
import numpy as np
from scorecard.evaluator import ModelEvaluator
from scorecard.calibrator import ScorecardCalibrator

def test_ks_statistic_calculation():
    y_true = np.array([0, 0, 1, 1, 1])
    y_prob = np.array([0.1, 0.2, 0.8, 0.9, 0.95])
    
    ks = ModelEvaluator.calculate_ks_statistic(y_true, y_prob)
    assert ks == 1.0  # Perfect separation

def test_scorecard_scaling():
    calibrator = ScorecardCalibrator(target_score=600, target_odds=50, pdo=20)
    
    # Mock scores dataframe
    df = pd.DataFrame({'score': [680, 560, 480, 400]})
    result_df = calibrator.assign_risk_bands(df)
    
    assert result_df.iloc[0]['decision'] == 'APPROVE'
    assert result_df.iloc[0]['risk_band'] == 'A - Auto Approve'
    assert result_df.iloc[1]['decision'] == 'REVIEW'
    assert result_df.iloc[3]['decision'] == 'REJECT'
