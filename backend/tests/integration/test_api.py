import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_predict_endpoint():
    payload = [{
        "loan_id": "TEST_001",
        "age": 35,
        "salary": 75000,
        "loan_amount": 10000,
        "roi": 0.12,
        "tenure": 24,
        "bureau_score": 750,
        "active_loans": 1,
        "credit_utilization": 0.3,
        "inquiries_6m": 0,
        "dpd": 0
    }]
    response = client.post("/api/v1/predict/batch", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "pd_12m" in data[0]
    assert data[0]["decision"] in ["APPROVE", "REVIEW", "REJECT"]

def test_stress_testing_endpoint():
    payload = {
        "scenario": "adverse",
        "macro_shocks": {"gdp": -0.01}
    }
    response = client.post("/api/v1/stress-testing/run", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"
