import React, { useState, useEffect } from 'react';
import { riskApi } from '../services/api';

const Portfolio = () => {
  const [loans, setLoans] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchLoans = async () => {
      try {
        const response = await riskApi.getPortfolioList();
        setLoans(response.data);
      } catch (error) {
        console.error("Failed to load portfolio:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchLoans();
  }, []);

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-slate-800">Portfolio Management</h1>
      <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
        <div className="p-6 border-b border-slate-200 flex justify-between items-center">
          <h3 className="font-semibold text-slate-800">Active Loan Tape (Live from Postgres)</h3>
          <button className="bg-bank-primary text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-800">Upload New Tape</button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm text-slate-600">
            <thead className="bg-slate-50 text-slate-700">
              <tr>
                <th className="p-4 font-semibold border-b">Loan ID</th>
                <th className="p-4 font-semibold border-b">Customer ID</th>
                <th className="p-4 font-semibold border-b">Loan Amount (₹)</th>
                <th className="p-4 font-semibold border-b">ROI (%)</th>
                <th className="p-4 font-semibold border-b">Tenure (M)</th>
                <th className="p-4 font-semibold border-b">DPD</th>
                <th className="p-4 font-semibold border-b">Status</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan="7" className="p-8 text-center text-slate-500">Loading Database...</td></tr>
              ) : loans.map((loan, idx) => (
                <tr key={idx} className="border-b border-slate-100 hover:bg-slate-50">
                  <td className="p-4 font-medium text-bank-secondary">{loan.loan_id}</td>
                  <td className="p-4">{loan.customer_id}</td>
                  <td className="p-4">{loan.loan_amount.toLocaleString()}</td>
                  <td className="p-4">{(loan.roi * 100).toFixed(2)}%</td>
                  <td className="p-4">{loan.tenure}</td>
                  <td className="p-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${loan.dpd > 30 ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'}`}>
                      {loan.dpd}
                    </span>
                  </td>
                  <td className="p-4">{loan.loan_status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Portfolio;
