from fastapi import APIRouter, HTTPException
from typing import List
from models.pydantic_schemas import LoanFeatureData, PredictionResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/batch", response_model=List[PredictionResponse])
async def predict_portfolio_pd(loans: List[LoanFeatureData]):
    """
    Accepts a batch of loan features and returns Probability of Default, 
    calculated Score, Risk Band, and Decision (Approve/Reject).
    """
    logger.info(f"Received prediction request for {len(loans)} accounts.")
    results = []
    for loan in loans:
        # Mocking prediction logic for API structure
        # In production, this loads the pipeline from joblib/MLflow
        pd_12m = 0.05 if loan.bureau_score > 700 else 0.15
        pd_lifetime = pd_12m * (loan.tenure / 12)
        score = int(800 - (pd_12m * 1000))
        risk_band = "A - Auto Approve" if score > 650 else "C - High Risk"
        decision = "APPROVE" if score > 650 else "REVIEW"
        
        results.append(PredictionResponse(
            loan_id=loan.loan_id,
            pd_12m=pd_12m,
            pd_lifetime=pd_lifetime,
            score=score,
            risk_band=risk_band,
            decision=decision
        ))
    return results
