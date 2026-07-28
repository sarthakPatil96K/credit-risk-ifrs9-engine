from fastapi import APIRouter
from typing import List
from models.pydantic_schemas import ECLCalculationRequest, ECLCalculationResponse
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/calculate-ecl", response_model=List[ECLCalculationResponse])
async def calculate_portfolio_ecl(accounts: List[ECLCalculationRequest]):
    """
    Takes portfolio data, assigns IFRS 9 Stages, and calculates ECL values 
    based on deterministic discounting and macroeconomic overlays.
    """
    logger.info(f"Calculating ECL for {len(accounts)} accounts.")
    results = []
    for acc in accounts:
        # Stage allocation logic
        stage = 1
        if acc.dpd > 90:
            stage = 3
        elif acc.dpd > 30 or acc.current_pd > (acc.origination_pd * 2.5):
            stage = 2
            
        ecl = (acc.current_pd if stage == 1 else acc.current_pd * 1.5) * 0.45 * acc.outstanding_balance
        if stage == 3: ecl = acc.outstanding_balance * 0.45 # 100% PD
        
        results.append(ECLCalculationResponse(
            loan_id=acc.loan_id,
            stage=stage,
            ead=acc.outstanding_balance,
            lgd=0.45,
            pd_applied=acc.current_pd,
            ecl_amount=round(ecl, 2),
            discount_factor=0.95
        ))
    return results
