import React, { useState } from 'react';
import { riskApi } from '../services/api';
import { ShieldAlert, PlayCircle, CheckCircle } from 'lucide-react';

const Ifrs9Engine = () => {
  const [running, setRunning] = useState(false);
  const [results, setResults] = useState(null);

  const triggerEngine = async () => {
    setRunning(true);
    // Simulating batch request to the engine
    const dummyPayload = [
      { loan_id: "LN_001", outstanding_balance: 500000, remaining_tenure: 36, roi: 0.12, current_pd: 0.05, origination_pd: 0.02, dpd: 15 },
      { loan_id: "LN_002", outstanding_balance: 1200000, remaining_tenure: 48, roi: 0.10, current_pd: 0.25, origination_pd: 0.03, dpd: 45 },
      { loan_id: "LN_003", outstanding_balance: 80000, remaining_tenure: 12, roi: 0.18, current_pd: 1.0, origination_pd: 0.05, dpd: 120 }
    ];
    try {
      const res = await riskApi.calculateECL(dummyPayload);
      setResults(res.data);
    } catch (e) {
      console.error(e);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center space-x-3">
        <ShieldAlert size={28} className="text-bank-primary" />
        <h1 className="text-2xl font-bold text-slate-800">IFRS 9 ECL Engine</h1>
      </div>
      
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6">
        <h3 className="text-lg font-semibold mb-2">Deterministic Calculation Engine</h3>
        <p className="text-slate-500 text-sm mb-6">Triggers Stage Allocation (1/2/3), Loss Given Default (LGD) multiplication, and Effective Interest Rate (EIR) Cashflow Discounting.</p>
        
        <button onClick={triggerEngine} disabled={running} className="flex items-center space-x-2 bg-bank-secondary hover:bg-blue-600 text-white px-6 py-3 rounded-lg font-medium transition-colors">
          {running ? <span className="animate-spin text-xl">↻</span> : <PlayCircle size={20} />}
          <span>{running ? 'Engine Running...' : 'Execute Month-End ECL Batch'}</span>
        </button>
      </div>

      {results && (
        <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden mt-6">
          <div className="p-4 bg-slate-50 border-b border-slate-200 flex items-center space-x-2">
            <CheckCircle className="text-green-500" size={20}/>
            <h3 className="font-semibold text-slate-700">Execution Results (Sample Output)</h3>
          </div>
          <table className="w-full text-left text-sm text-slate-600">
            <thead className="bg-slate-50 text-slate-700">
              <tr>
                <th className="p-4 font-semibold border-b">Loan ID</th>
                <th className="p-4 font-semibold border-b">Allocated Stage</th>
                <th className="p-4 font-semibold border-b">Exposure (EAD)</th>
                <th className="p-4 font-semibold border-b">PiT PD</th>
                <th className="p-4 font-semibold border-b">Calculated ECL</th>
              </tr>
            </thead>
            <tbody>
              {results.map((r, i) => (
                <tr key={i} className="border-b border-slate-100">
                  <td className="p-4 font-medium">{r.loan_id}</td>
                  <td className="p-4">
                    <span className={`px-3 py-1 rounded-full text-xs font-bold ${r.stage === 1 ? 'bg-green-100 text-green-700' : r.stage === 2 ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'}`}>
                      Stage {r.stage}
                    </span>
                  </td>
                  <td className="p-4">₹{r.ead.toLocaleString()}</td>
                  <td className="p-4">{(r.pd_applied * 100).toFixed(2)}%</td>
                  <td className="p-4 font-bold text-slate-800">₹{r.ecl_amount.toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
export default Ifrs9Engine;
