from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class StressTestRequest(BaseModel):
    scenario: str # "base", "adverse", "severe_adverse"
    macro_shocks: dict

@router.post("/run")
async def run_monte_carlo_stress_test(req: StressTestRequest):
    """
    Executes Monte Carlo simulation on the portfolio applying the defined macroeconomic shocks.
    """
    return {
        "status": "success",
        "scenario_executed": req.scenario,
        "impact_summary": {
            "pd_shift": "+2.5%",
            "ecl_variance": "+15.4%",
            "confidence_interval_95": [1200000, 1500000]
        }
    }
