import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class DriftDetector:
    """
    Calculates Population Stability Index (PSI) and Characteristic Stability Index (CSI).
    IFRS 9 models require rigorous drift monitoring.
    """
    @staticmethod
    def calculate_psi(expected, actual, buckets=10):
        """
        Calculates PSI for continuous or categorical distributions.
        """
        def build_buckets(series, bins):
            if pd.api.types.is_numeric_dtype(series):
                return pd.qcut(series, q=bins, duplicates='drop', retbins=True)
            else:
                return series.value_counts(normalize=True), None

        if pd.api.types.is_numeric_dtype(expected):
            # Numeric PSI
            _, bins = build_buckets(expected, buckets)
            
            exp_pct = pd.cut(expected, bins=bins, include_lowest=True).value_counts(normalize=True)
            act_pct = pd.cut(actual, bins=bins, include_lowest=True).value_counts(normalize=True)
        else:
            # Categorical PSI
            exp_pct = expected.value_counts(normalize=True)
            act_pct = actual.value_counts(normalize=True)

        # Align indexes and fill missing categories with a small epsilon
        df = pd.DataFrame({'Expected': exp_pct, 'Actual': act_pct}).fillna(0.0001)
        df['Expected'] = np.where(df['Expected'] == 0, 0.0001, df['Expected'])
        df['Actual'] = np.where(df['Actual'] == 0, 0.0001, df['Actual'])

        df['PSI'] = (df['Actual'] - df['Expected']) * np.log(df['Actual'] / df['Expected'])
        return df['PSI'].sum()

    @classmethod
    def monitor_portfolio(cls, df_train, df_current, features):
        psi_report = {}
        for feature in features:
            if feature in df_train.columns and feature in df_current.columns:
                psi_val = cls.calculate_psi(df_train[feature], df_current[feature])
                psi_report[feature] = psi_val
        
        report_df = pd.DataFrame(list(psi_report.items()), columns=['Feature', 'PSI'])
        report_df['Status'] = np.where(report_df['PSI'] < 0.1, 'Green (Stable)', 
                              np.where(report_df['PSI'] < 0.2, 'Yellow (Slight Drift)', 'Red (High Drift)'))
        return report_df
