from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date

class LoanFeatureData(BaseModel):
    loan_id: str = Field(..., description="Unique Loan Identifier")
    age: int
    salary: float
    loan_amount: float
    roi: float
    tenure: int
    bureau_score: int
    active_loans: int
    credit_utilization: float
    inquiries_6m: int
    dpd: int = Field(default=0, description="Days Past Due")
    
class PredictionResponse(BaseModel):
    loan_id: str
    pd_12m: float
    pd_lifetime: float
    score: int
    risk_band: str
    decision: str

class ECLCalculationRequest(BaseModel):
    loan_id: str
    outstanding_balance: float
    remaining_tenure: int
    roi: float
    current_pd: float
    origination_pd: float
    dpd: int
    macro_scalar_12m: float = 0.0
    macro_scalar_lifetime: float = 0.0

class ECLCalculationResponse(BaseModel):
    loan_id: str
    stage: int
    ead: float
    lgd: float
    pd_applied: float
    ecl_amount: float
    discount_factor: float
