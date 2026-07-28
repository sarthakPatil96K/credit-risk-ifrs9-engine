from fastapi import APIRouter

router = APIRouter()

@router.get("/psi")
async def get_psi_metrics():
    """
    Returns Population Stability Index metrics to the frontend dashboard.
    """
    return {
        "bureau_score_psi": 0.04,
        "salary_psi": 0.02,
        "status": "Stable"
    }
