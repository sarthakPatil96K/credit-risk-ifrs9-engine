from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import portfolio, prediction, ifrs9, stress_testing, monitoring, dashboard

app = FastAPI(title="IFRS 9 Expected Credit Loss Engine API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(portfolio.router, prefix="/api/v1/portfolio", tags=["Portfolio"])
app.include_router(prediction.router, prefix="/api/v1/predict", tags=["PD Prediction"])
app.include_router(ifrs9.router, prefix="/api/v1/ifrs9", tags=["IFRS 9 ECL"])
app.include_router(stress_testing.router, prefix="/api/v1/stress-testing", tags=["Stress Testing"])
app.include_router(monitoring.router, prefix="/api/v1/monitoring", tags=["Portfolio Monitoring"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
