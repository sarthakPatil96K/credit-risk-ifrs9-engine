import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const apiClient = axios.create({
    baseURL: API_BASE_URL,
    headers: { 'Content-Type': 'application/json' }
});

export const riskApi = {
    getHealth: () => apiClient.get('/health'),
    getDashboardSummary: () => apiClient.get('/dashboard/summary'),
    getPortfolioList: () => apiClient.get('/portfolio/list'),
    predictPD: (data) => apiClient.post('/predict/batch', data),
    calculateECL: (data) => apiClient.post('/ifrs9/calculate-ecl', data),
    runStressTest: (scenario, shocks) => apiClient.post('/stress-testing/run', { scenario, macro_shocks: shocks }),
    getMonitoringMetrics: () => apiClient.get('/monitoring/psi')
};
