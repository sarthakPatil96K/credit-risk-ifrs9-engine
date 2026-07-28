import pandas as pd
import scorecardpy as sc
from sklearn.base import BaseEstimator, TransformerMixin
import logging

logger = logging.getLogger(__name__)

class WOETransformer(BaseEstimator, TransformerMixin):
    """
    Wraps scorecardpy WOE binning to make it scikit-learn pipeline compatible.
    """
    def __init__(self, target_col='target', iv_threshold=0.02, min_pct_fine_bin=0.05):
        self.target_col = target_col
        self.iv_threshold = iv_threshold
        self.min_pct_fine_bin = min_pct_fine_bin
        self.bins_ = None
        self.iv_dict_ = None
        self.selected_features_ = []

    def fit(self, X, y):
        df = X.copy()
        df[self.target_col] = y
        
        logger.info("Running WOE Binning...")
        # Automatically bin features
        self.bins_ = sc.woebin(df, y=self.target_col, min_pct_fine_bin=self.min_pct_fine_bin, print_step=0)
        
        # Calculate IV and filter
        self.iv_dict_ = {col: self.bins_[col]['total_iv'].iloc[0] for col in self.bins_.keys()}
        
        self.selected_features_ = [col for col, iv in self.iv_dict_.items() if iv >= self.iv_threshold]
        logger.info(f"Selected {len(self.selected_features_)} features out of {len(self.bins_)} based on IV threshold {self.iv_threshold}")
        
        return self

    def transform(self, X):
        logger.info("Applying WOE transformation...")
        X_out = sc.woebin_ply(X, self.bins_, print_step=0)
        
        # Format column names to remove '_woe' suffix to keep consistency, or keep it depending on downstream
        return X_out
