import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
import logging

logger = logging.getLogger(__name__)

class BankingImputer(BaseEstimator, TransformerMixin):
    """
    Custom imputer handling banking-specific missing value indicators 
    (e.g., -999, -9999) and standard NaNs.
    """
    def __init__(self, numeric_strategy='median', categorical_strategy='missing', missing_indicators=[-999, -9999, -99999]):
        self.numeric_strategy = numeric_strategy
        self.categorical_strategy = categorical_strategy
        self.missing_indicators = missing_indicators
        self.imputation_values_ = {}

    def fit(self, X, y=None):
        X_temp = X.copy()
        X_temp.replace(self.missing_indicators, np.nan, inplace=True)
        
        for col in X_temp.columns:
            if pd.api.types.is_numeric_dtype(X_temp[col]):
                if self.numeric_strategy == 'median':
                    self.imputation_values_[col] = X_temp[col].median()
                elif self.numeric_strategy == 'mean':
                    self.imputation_values_[col] = X_temp[col].mean()
                elif self.numeric_strategy == 'zero':
                    self.imputation_values_[col] = 0
            else:
                if self.categorical_strategy == 'mode':
                    self.imputation_values_[col] = X_temp[col].mode()[0]
                else:
                    self.imputation_values_[col] = 'Missing'
        return self

    def transform(self, X):
        X_out = X.copy()
        X_out.replace(self.missing_indicators, np.nan, inplace=True)
        for col, val in self.imputation_values_.items():
            if col in X_out.columns:
                X_out[col] = X_out[col].fillna(val)
        return X_out

class OutlierCapper(BaseEstimator, TransformerMixin):
    """
    Caps outliers using the IQR method (typical for risk models to prevent extreme values from distorting linear weights).
    """
    def __init__(self, lower_percentile=0.01, upper_percentile=0.99):
        self.lower_percentile = lower_percentile
        self.upper_percentile = upper_percentile
        self.caps_ = {}

    def fit(self, X, y=None):
        for col in X.columns:
            if pd.api.types.is_numeric_dtype(X[col]):
                self.caps_[col] = {
                    'lower': X[col].quantile(self.lower_percentile),
                    'upper': X[col].quantile(self.upper_percentile)
                }
        return self

    def transform(self, X):
        X_out = X.copy()
        for col, caps in self.caps_.items():
            if col in X_out.columns:
                X_out[col] = np.clip(X_out[col], a_min=caps['lower'], a_max=caps['upper'])
        return X_out
