import React, { useState } from 'react';
import { Activity } from 'lucide-react';

const StressTesting = () => {
  const [scenario, setScenario] = useState('adverse');
  const [simulations, setSimulations] = useState(1000);
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState(null);

  const executeStressTest = () => {
    setRunning(true);
    setTimeout(() => {
      // Dynamic mock response based on user input
      const impact = scenario === 'severe' ? 24.5 : scenario === 'adverse' ? 15.4 : 5.2;
      setResult({
        status: "success",
        scenario_executed: scenario,
        simulations_run: simulations,
        impact_summary: {
          pd_shift: `+${(impact / 6).toFixed(1)}%`,
          ecl_variance: `+${impact}%`,
          confidence_interval_95: [1200000, 1500000]
        }
      });
      setRunning(false);
    }, 1200);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center space-x-3">
        <Activity size={28} className="text-bank-primary" />
        <h1 className="text-2xl font-bold text-slate-800">Macro Stress Testing</h1>
      </div>
      
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <h3 className="text-lg font-semibold mb-4">Monte Carlo Simulation Parameters</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">Scenario</label>
            <select 
              className="w-full border border-slate-300 rounded-lg p-2.5 bg-slate-50"
              value={scenario}
              onChange={(e) => setScenario(e.target.value)}
            >
              <option value="mild">Mild (Baseline Adjustment)</option>
              <option value="adverse">Adverse (Mild Recession)</option>
              <option value="severe">Severe Adverse (Pandemic/Crash)</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-2">Simulations</label>
            <input 
              type="number" 
              className="w-full border border-slate-300 rounded-lg p-2.5 bg-slate-50"
              value={simulations}
              onChange={(e) => setSimulations(e.target.value)}
            />
          </div>
        </div>
        <button 
          onClick={executeStressTest}
          disabled={running}
          className="bg-bank-secondary hover:bg-blue-700 text-white px-6 py-2.5 rounded-lg font-medium transition-colors"
        >
          {running ? 'Running Simulations...' : 'Execute Stress Test'}
        </button>
      </div>

      {result && (
        <div className="bg-slate-900 rounded-xl p-6 shadow-sm border border-slate-800 text-green-400 font-mono text-sm overflow-x-auto">
          <h3 className="text-slate-100 font-sans font-semibold mb-4 text-lg">Simulation Results</h3>
          <pre>{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}
    </div>
  );
};
export default StressTesting;
