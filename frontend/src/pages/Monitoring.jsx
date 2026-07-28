import React, { useState, useEffect } from 'react';
import { riskApi } from '../services/api';
import { BarChart3, Activity } from 'lucide-react';

const Monitoring = () => {
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    riskApi.getMonitoringMetrics().then(res => setMetrics(res.data));
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center space-x-3">
        <BarChart3 size={28} className="text-bank-primary" />
        <h1 className="text-2xl font-bold text-slate-800">Model & Portfolio Monitoring</h1>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <h3 className="text-lg font-semibold border-b pb-3 mb-4 flex items-center"><Activity size={18} className="mr-2"/> Population Stability Index (PSI)</h3>
          {metrics ? (
            <div className="space-y-4">
              <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                <span className="font-medium text-slate-700">Bureau Score Drift</span>
                <span className="px-3 py-1 bg-green-100 text-green-700 font-bold rounded text-sm">{metrics.bureau_score_psi} (Stable)</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                <span className="font-medium text-slate-700">Salary Distribution</span>
                <span className="px-3 py-1 bg-green-100 text-green-700 font-bold rounded text-sm">{metrics.salary_psi} (Stable)</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
                <span className="font-medium text-slate-700">Credit Utilization</span>
                <span className="px-3 py-1 bg-yellow-100 text-yellow-700 font-bold rounded text-sm">0.12 (Monitor)</span>
              </div>
            </div>
          ) : <p>Loading metrics...</p>}
        </div>
        
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
          <h3 className="text-lg font-semibold border-b pb-3 mb-4 flex items-center"><Activity size={18} className="mr-2"/> Model Performance (KS & Gini)</h3>
          <p className="text-slate-500 text-sm mb-4">Latest validation metrics from Airflow retraining pipeline.</p>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between text-sm mb-1"><span className="font-medium">KS Statistic</span><span className="font-bold">54.2%</span></div>
              <div className="w-full bg-slate-200 rounded-full h-2.5"><div className="bg-bank-secondary h-2.5 rounded-full" style={{width: '54.2%'}}></div></div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-1"><span className="font-medium">Gini Coefficient</span><span className="font-bold">62.8%</span></div>
              <div className="w-full bg-slate-200 rounded-full h-2.5"><div className="bg-bank-primary h-2.5 rounded-full" style={{width: '62.8%'}}></div></div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-1"><span className="font-medium">ROC AUC</span><span className="font-bold">81.4%</span></div>
              <div className="w-full bg-slate-200 rounded-full h-2.5"><div className="bg-emerald-500 h-2.5 rounded-full" style={{width: '81.4%'}}></div></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
export default Monitoring;
