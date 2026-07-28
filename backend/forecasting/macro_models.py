import pandas as pd
import numpy as np
from statsmodels.tsa.vector_ar.var_model import VAR
from statsmodels.tsa.arima.model import ARIMA
import logging

logger = logging.getLogger(__name__)

class MacroForecaster:
    """
    Macroeconomic forecasting engine using Vector Autoregression (VAR) 
    and ARIMA to predict GDP growth, inflation, interest rates, and unemployment.
    """
    def __init__(self):
        self.var_model_ = None
        self.fitted_var_ = None

    def fit_var(self, macro_df, maxlags=4):
        logger.info("Fitting VAR model on macro-economic indicators...")
        # Ensure index is datetime frequency
        df = macro_df.copy()
        if 'reporting_date' in df.columns:
            df['reporting_date'] = pd.to_datetime(df['reporting_date'])
            df.set_index('reporting_date', inplace=True)
            
        df = df.asfreq('MS') # Month start frequency
        self.var_model_ = VAR(df)
        self.fitted_var_ = self.var_model_.fit(maxlags=maxlags, ic='aic')
        logger.info(f"VAR model fitted with optimal lag: {self.fitted_var_.k_ar}")
        return self.fitted_var_

    def forecast_macro(self, steps=12):
        """
        Forecasts macro variables for future months (e.g., 12 months ahead for IFRS 9).
        """
        if not self.fitted_var_:
            raise ValueError("VAR model has not been fitted. Call fit_var() first.")
            
        logger.info(f"Forecasting macro variables for {steps} steps ahead...")
        lag_order = self.fitted_var_.k_ar
        last_values = self.fitted_var_.endog[-lag_order:]
        
        forecast = self.fitted_var_.forecast(last_values, steps=steps)
        forecast_df = pd.DataFrame(forecast, columns=self.fitted_var_.names)
        return forecast_df

class MonteCarloStressTester:
    """
    Performs Monte Carlo stress testing by generating 1,000 randomized macro scenarios 
    to estimate confidence intervals for PD and ECL distribution.
    """
    def __init__(self, n_scenarios=1000):
        self.n_scenarios = n_scenarios

    def simulate_scenarios(self, baseline_forecast, volatility_matrix=None):
        logger.info(f"Running Monte Carlo simulation with {self.n_scenarios} scenarios...")
        steps = len(baseline_forecast)
        columns = baseline_forecast.columns
        
        simulated_scenarios = {}
        for col in columns:
            mean_path = baseline_forecast[col].values
            # Default variance assumption if matrix not provided
            std_dev = np.std(mean_path) * 0.5 if np.std(mean_path) > 0 else 0.01
            
            # Generate random shocks around baseline using normal distribution
            shocks = np.random.normal(loc=0.0, scale=std_dev, size=(self.n_scenarios, steps))
            scenario_matrix = mean_path + shocks
            simulated_scenarios[col] = scenario_matrix
            
        logger.info("Monte Carlo scenario generation complete.")
        return simulated_scenarios
