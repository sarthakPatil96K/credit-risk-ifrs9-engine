# Enterprise IFRS 9 Expected Credit Loss (ECL) & Risk Engine

![Platform Status](https://img.shields.io/badge/Status-Active-brightgreen)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![React](https://img.shields.io/badge/Frontend-React_18-61DAFB)
![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL_14-336791)
![Python](https://img.shields.io/badge/Language-Python_3.9-FFE873)

An enterprise-grade, end-to-end Credit Risk and IFRS 9 ECL calculation platform. Built with modern banking architectures, it handles the entire credit lifecycle: from machine-learning-driven Probability of Default (PD) underwriting, to real-time portfolio monitoring, and month-end IFRS 9 Expected Credit Loss batch processing.

![Executive Dashboard](./assets/dashboard.png)

---

## 🚀 Key Capabilities

*   **Machine Learning Underwriting:** LightGBM/XGBoost models integrated via FastAPI for accurate Probability of Default (PD) scoring and Risk Band allocation at origination.
*   **IFRS 9 Deterministic Engine:** Automated Stage Allocation (Stage 1, 2, 3) and Expected Credit Loss computations utilizing PD, LGD (Loss Given Default), and EAD (Exposure at Default).
*   **Macro-Economic Stress Testing:** Monte Carlo simulations applying localized macro shocks (e.g., GDP contractions, interest rate hikes) to forecast portfolio impact.
*   **Continuous Model Monitoring:** Automated calculation of Population Stability Index (PSI), KS Statistic, and Gini coefficient to detect data drift and model degradation.
*   **Executive UI:** React-based single-page application featuring live DataGrids, Recharts visualizations, and dynamic KPI tracking.

---

## 🖥️ Platform Showcase

### 1. Portfolio Management (Live DataGrid)
Interactive view of the active loan tape, querying live data from the PostgreSQL warehouse with automatic Days Past Due (DPD) flag formatting.
![Portfolio View](./assets/portfolio.png)

### 2. IFRS 9 ECL Calculation Engine
The deterministic batch engine that triggers Stage Allocation and Effective Interest Rate (EIR) Cashflow Discounting to calculate the final PiT (Point-in-Time) ECL per account.
![IFRS 9 Engine](./assets/ifrs9.png)

### 3. Macro Stress Testing
Dynamic Monte Carlo simulations allowing risk managers to inject custom macro-economic shocks (Mild, Adverse, Severe) and observe 95% Confidence Interval ECL variances.
![Stress Testing](./assets/stress_testing.png)

### 4. Continuous Monitoring (PSI & Model Drift)
Real-time tracking of underwriting model performance, ensuring regulatory compliance and triggering Airflow retraining pipelines when drift thresholds are breached.
![Model Monitoring](./assets/monitoring.png)

### 5. Platform Settings
Dynamic configuration panel for Database connections, API Key rotation, and Webhook management.
![Settings](./assets/settings.png)

---

## 🏗️ System Architecture

The platform follows a decoupled 3-tier microservice architecture, entirely orchestrated via Docker Compose.

```mermaid
graph LR
    A[React SPA] <-->|HTTP/REST| B(FastAPI Backend)
    B <-->|TCP/5432| C[(PostgreSQL)]
    B -.-> D[LightGBM Models]
    C -.-> E[Materialized Views]
```
    Data Tier (PostgreSQL 14): Snowflake schema optimized for OLAP aggregations. Materialized views pre-compute heavy KPIs to ensure the Executive Dashboard loads instantly.

    Backend Tier (Python / FastAPI): Modular REST API handling ML inference, financial mathematics, and stress testing simulations.

    Frontend Tier (React 18 / Nginx): Nginx serves the static compiled React files and acts as a Reverse Proxy, routing API traffic seamlessly to bypass CORS. UI built with Tailwind CSS and Recharts.

⚡ Quick Start
Prerequisites

    Docker & Docker Compose

Installation

    Clone the repository:
    Bash

    git clone [https://github.com/sarthakPatil96K/credit-risk-ifrs9-engine.git](https://github.com/sarthakPatil96K/credit-risk-ifrs9-engine.git)
    cd credit-risk-ifrs9-engine

    Start the Enterprise Stack:
    Bash

    docker-compose -f docker/docker-compose.yml up --build -d

    Access the Platform:

        Executive Dashboard: http://localhost

        API Documentation (Swagger): http://localhost:8000/docs

🧪 Testing & Validation

This project includes a robust Pytest suite designed for Model Validation and Regulatory Auditing, covering quantitative math verification (KS statistics), Stage mapping logic, and integration endpoints.

To run the test suite inside the containerized environment:
Bash

docker exec -it docker-backend-1 pytest

Built as a comprehensive demonstration of Full-Stack Enterprise Risk Engineering.
