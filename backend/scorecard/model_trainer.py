import pandas as pd
import numpy as np
import logging
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV
import lightgbm as lgb
import xgboost as xgb
import joblib

logger = logging.getLogger(__name__)

class PDModelTrainer:
    """
    Trains and compares multiple machine learning models for Probability of Default (PD) estimation.
    Supports Logistic Regression (L1/L2), LightGBM, and XGBoost.
    """
    def __init__(self, random_state=42):
        self.random_state = random_state
        self.models = {
            'lr_l1': LogisticRegression(penalty='l1', solver='liblinear', random_state=random_state, class_weight='balanced', max_iter=1000),
            'lr_l2': LogisticRegression(penalty='l2', solver='lbfgs', random_state=random_state, class_weight='balanced', max_iter=1000),
            'lightgbm': lgb.LGBMClassifier(random_state=random_state, class_weight='balanced', n_estimators=100),
            'xgboost': xgb.XGBClassifier(random_state=random_state, scale_pos_weight=1, use_label_encoder=False, eval_metric='logloss')
        }
        self.trained_models_ = {}

    def train_all(self, X_train, y_train):
        logger.info("Starting model training for all algorithms...")
        for name, model in self.models.items():
            logger.info(f"Training {name}...")
            model.fit(X_train, y_train)
            self.trained_models_[name] = model
        logger.info("All models trained successfully.")
        return self.trained_models_

    def hyperparameter_tuning(self, X_train, y_train, model_name='lightgbm'):
        logger.info(f"Starting Hyperparameter Tuning for {model_name}...")
        
        if model_name == 'lightgbm':
            param_grid = {
                'learning_rate': [0.01, 0.05, 0.1],
                'max_depth': [3, 5, 7],
                'num_leaves': [15, 31, 63],
                'subsample': [0.8, 1.0]
            }
            base_model = self.models['lightgbm']
        elif model_name == 'lr_l1':
            param_grid = {'C': [0.01, 0.1, 1.0, 10.0]}
            base_model = self.models['lr_l1']
        else:
            raise ValueError("Tuning not implemented for this model yet.")

        grid_search = GridSearchCV(estimator=base_model, param_grid=param_grid, cv=5, scoring='roc_auc', n_jobs=-1)
        grid_search.fit(X_train, y_train)
        
        logger.info(f"Best parameters for {model_name}: {grid_search.best_params_}")
        self.trained_models_[model_name] = grid_search.best_estimator_
        return grid_search.best_estimator_

    def save_model(self, model_name, filepath):
        if model_name in self.trained_models_:
            joblib.dump(self.trained_models_[model_name], filepath)
            logger.info(f"Model {model_name} saved to {filepath}")
        else:
            raise ValueError(f"Model {model_name} has not been trained yet.")
