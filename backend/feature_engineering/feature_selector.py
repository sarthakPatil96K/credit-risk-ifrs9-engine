import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin

class CorrelationFilter(BaseEstimator, TransformerMixin):
    """
    Removes highly correlated features. Keeps the one with the higher Information Value (IV) if iv_dict is provided.
    """
    def __init__(self, threshold=0.7, iv_dict=None):
        self.threshold = threshold
        self.iv_dict = iv_dict
        self.drop_features_ = []

    def fit(self, X, y=None):
        corr_matrix = X.corr().abs()
        upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        
        for column in upper.columns:
            correlated_cols = upper[column][upper[column] > self.threshold].index.tolist()
            if correlated_cols:
                if self.iv_dict:
                    # Compare IVs and drop the weaker one
                    col_iv = self.iv_dict.get(column, 0)
                    for corr_col in correlated_cols:
                        corr_iv = self.iv_dict.get(corr_col, 0)
                        if col_iv <= corr_iv:
                            self.drop_features_.append(column)
                            break
                else:
                    self.drop_features_.append(column)
                    
        self.drop_features_ = list(set(self.drop_features_))
        return self

    def transform(self, X):
        return X.drop(columns=self.drop_features_, errors='ignore')
