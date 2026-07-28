import pandas as pd
import numpy as np
import logging
from sklearn.metrics import (
    roc_auc_score, roc_curve, precision_recall_curve, confusion_matrix,
    f1_score, precision_score, recall_score, brier_score_loss
)
from sklearn.calibration import calibration_curve
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

class ModelEvaluator:
    """
    Evaluates credit risk models using banking standard metrics: KS, Gini, ROC AUC, Lift, Gain.
    """
    @staticmethod
    def calculate_ks_statistic(y_true, y_prob):
        df = pd.DataFrame({'target': y_true, 'prob': y_prob})
        df = df.sort_values(by='prob', ascending=False).reset_index(drop=True)
        
        df['good'] = 1 - df['target']
        df['bad'] = df['target']
        
        df['cum_good'] = df['good'].cumsum() / df['good'].sum()
        df['cum_bad'] = df['bad'].cumsum() / df['bad'].sum()
        
        df['ks_diff'] = np.abs(df['cum_bad'] - df['cum_good'])
        ks_stat = df['ks_diff'].max()
        return ks_stat

    @classmethod
    def evaluate_model(cls, model_name, y_true, y_prob, y_pred):
        auc = roc_auc_score(y_true, y_prob)
        gini = 2 * auc - 1
        ks = cls.calculate_ks_statistic(y_true, y_prob)
        brier = brier_score_loss(y_true, y_prob)
        
        metrics = {
            'Model': model_name,
            'ROC_AUC': round(auc, 4),
            'Gini': round(gini, 4),
            'KS_Stat': round(ks, 4),
            'Brier_Score': round(brier, 4),
            'Precision': round(precision_score(y_true, y_pred), 4),
            'Recall': round(recall_score(y_true, y_pred), 4),
            'F1_Score': round(f1_score(y_true, y_pred), 4)
        }
        return metrics

    @staticmethod
    def plot_roc_curve(y_true, y_prob, filepath=None):
        fpr, tpr, _ = roc_curve(y_true, y_prob)
        auc = roc_auc_score(y_true, y_prob)
        
        plt.figure(figsize=(8, 6))
        plt.plot(fpr, tpr, label=f'ROC curve (AUC = {auc:.3f})')
        plt.plot([0, 1], [0, 1], 'k--')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('Receiver Operating Characteristic (ROC)')
        plt.legend(loc='lower right')
        if filepath:
            plt.savefig(filepath)
        plt.close()

    @staticmethod
    def plot_calibration_curve(y_true, y_prob, n_bins=10, filepath=None):
        prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=n_bins, strategy='quantile')
        
        plt.figure(figsize=(8, 6))
        plt.plot(prob_pred, prob_true, marker='o', linewidth=1, label='Model')
        plt.plot([0, 1], [0, 1], linestyle='--', color='gray', label='Perfectly Calibrated')
        plt.xlabel('Mean Predicted Probability')
        plt.ylabel('Fraction of Positives')
        plt.title('Calibration Curve (Reliability Diagram)')
        plt.legend()
        if filepath:
            plt.savefig(filepath)
        plt.close()
