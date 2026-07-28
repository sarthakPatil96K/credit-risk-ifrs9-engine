from fastapi import APIRouter
from database.connection import fetch_data

router = APIRouter()

@router.get("/list")
async def get_portfolio_list(limit: int = 50):
    query = f"""
        SELECT lm.loan_id, lm.customer_id, lm.loan_amount, lm.roi, lm.tenure, lm.loan_status, COALESCE(c.dpd, 0) as dpd
        FROM loan_master lm
        LEFT JOIN collections c ON lm.loan_id = c.loan_id
        LIMIT {limit}
    """
    df = fetch_data(query)
    return df.to_dict(orient="records")
