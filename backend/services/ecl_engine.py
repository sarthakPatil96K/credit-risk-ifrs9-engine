import pandas as pd
import numpy as np
import logging

logger = logging.getLogger(__name__)

class IFRS9ECLCalculator:
    """
    IFRS 9 Expected Credit Loss Engine.
    Calculates Stage 1, 2, and 3 classifications, Exposure at Default (EAD), 
    Loss Given Default (LGD), Point-in-Time (PiT) PDs, and discounted ECL values.
    """
    def __init__(self, base_lgd=0.45, cc_factor=1.0):
        self.base_lgd = base_lgd # Corporate/Retail standard base Loss Given Default (45%)
        self.cc_factor = cc_factor # Credit Conversion Factor for undrawn limits

    def determine_stage(self, df):
        """
        Classifies accounts into IFRS 9 Stages.
        Stage 1: 0-30 DPD and no Significant Increase in Credit Risk (SICR)
        Stage 2: 31-90 DPD OR SICR (e.g., PD > threshold)
        Stage 3: > 90 DPD (Credit Impaired / Default)
        """
        logger.info("Determining IFRS 9 Stages...")
        
        # Default to Stage 1
        df['stage'] = 1
        
        # Stage 2 conditions (SICR)
        # Simplified SICR logic: PD increased by more than 250% relative OR absolute increase > 5%
        sicr_condition = (df['current_pd'] > (df['origination_pd'] * 2.5)) | ((df['current_pd'] - df['origination_pd']) > 0.05)
        stage_2_dpd = (df['dpd'] > 30) & (df['dpd'] <= 90)
        
        df.loc[sicr_condition | stage_2_dpd, 'stage'] = 2
        
        # Stage 3 conditions (Default)
        df.loc[df['dpd'] > 90, 'stage'] = 3
        
        return df

    def calculate_ead_profile(self, outstanding_balance, eir, remaining_tenure):
        """
        Simulates amortizing EAD over the remaining tenure.
        Returns an array of future EADs (Exposure at Default).
        """
        if remaining_tenure <= 0:
            return np.array([outstanding_balance])
        
        # Simplified straight-line principal amortization for expected balances
        # In a full-scale engine, this uses exact repayment schedules and prepayment models
        principal_payment = outstanding_balance / remaining_tenure
        ead_profile = np.maximum(0, outstanding_balance - principal_payment * np.arange(remaining_tenure))
        return ead_profile

    def calculate_pit_pd(self, ttc_pd, macro_scalar):
        """
        Converts Through-The-Cycle (TTC) PD to Point-in-Time (PiT) PD using a macro-economic scalar (Z-factor).
        Utilizes a Logistic Shift / Vasicek approximation.
        """
        # Convert PD to odds
        ttc_pd = np.clip(ttc_pd, 1e-6, 1 - 1e-6) # Prevent division by zero
        odds = ttc_pd / (1 - ttc_pd)
        
        # Shift odds by macroeconomic scalar and convert back to PD
        shifted_odds = odds * np.exp(macro_scalar)
        pit_pd = shifted_odds / (1 + shifted_odds)
        return pit_pd

    def calculate_ecl(self, df, macro_scalar_12m=0.0, macro_scalar_lifetime=0.0):
        """
        Calculates the Expected Credit Loss for the portfolio.
        Formula: Sum of (Marginal PD * LGD * EAD * Discount Factor) over time.
        """
        logger.info("Calculating Expected Credit Loss (ECL)...")
        
        df = self.determine_stage(df)
        ecl_results = []
        
        for _, row in df.iterrows():
            stage = row['stage']
            eir = row['roi'] / 12  # Monthly Effective Interest Rate for discounting
            bal = row['outstanding_balance']
            tenure = int(row['remaining_tenure'])
            
            # Apply Macro Overlays to get PiT PD
            pd_12m = self.calculate_pit_pd(row['current_pd'], macro_scalar_12m)
            
            # Simplistic scaling of 12M PD to Lifetime PD using tenure
            pd_lifetime = np.clip(pd_12m * (tenure / 12), 0, 1.0)
            pd_lifetime = self.calculate_pit_pd(pd_lifetime, macro_scalar_lifetime) 
            
            ead_profile = self.calculate_ead_profile(bal, eir, tenure)
            
            if stage == 1:
                # 12-Month ECL calculation
                calc_months = min(12, tenure)
                if calc_months == 0: calc_months = 1
                
                # Constant marginal PD approximation
                marginal_pd = pd_12m / calc_months
                
                ecl = 0
                for t in range(calc_months):
                    discount_factor = 1 / ((1 + eir) ** (t + 1))
                    ead_t = ead_profile[t] if t < len(ead_profile) else 0
                    ecl += marginal_pd * self.base_lgd * ead_t * discount_factor
                    
            elif stage == 2:
                # Lifetime ECL (Performing, but high risk)
                calc_months = tenure if tenure > 0 else 1
                marginal_pd = pd_lifetime / calc_months
                
                ecl = 0
                for t in range(calc_months):
                    discount_factor = 1 / ((1 + eir) ** (t + 1))
                    ead_t = ead_profile[t] if t < len(ead_profile) else 0
                    ecl += marginal_pd * self.base_lgd * ead_t * discount_factor
                    
            else:
                # Stage 3: Lifetime ECL (Credit Impaired)
                # PD is exactly 100%
                ecl = 1.0 * self.base_lgd * bal # Immediate impairment calculation
            
            ecl_results.append({
                'loan_id': row['loan_id'],
                'stage': stage,
                'ead': bal,
                'lgd': self.base_lgd,
                'pd': pd_12m if stage == 1 else (1.0 if stage == 3 else pd_lifetime),
                'discount_factor': 1 / ((1 + eir) ** min(12, tenure)), # Sample snapshot factor
                'ecl_amount': round(ecl, 2)
            })
            
        ecl_df = pd.DataFrame(ecl_results)
        logger.info("ECL calculation completed.")
        return ecl_df
