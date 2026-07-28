import React, { useState, useEffect } from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { AlertCircle, TrendingUp, Users, DollarSign } from 'lucide-react';
import { riskApi } from '../services/api';

const StatCard = ({ title, value, subtext, icon, trend }) => (
  <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-200 flex items-start justify-between">
    <div>
      <p className="text-sm font-medium text-slate-500 mb-1">{title}</p>
      <h3 className="text-2xl font-bold text-slate-800">{value}</h3>
      <p className={`text-xs mt-2 font-medium ${trend === 'up' ? 'text-bank-risk' : 'text-bank-safe'}`}>
        {subtext}
      </p>
    </div>
    <div className="p-3 bg-slate-50 rounded-lg text-bank-secondary">{icon}</div>
  </div>
);

const Dashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await riskApi.getDashboardSummary();
        setData(response.data);
      } catch (error) {
        console.error("Error fetching dashboard data:", error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) return <div className="flex items-center justify-center h-full text-lg font-semibold text-slate-500">Loading live data from PostgreSQL...</div>;
  if (!data || data.error) return <div className="text-red-500">Error loading data. Is the backend running?</div>;

  const formatCurrency = (val) => `₹${(val / 10000000).toFixed(2)} Cr`;
  const formatPct = (val) => `${(val * 100).toFixed(2)}%`;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-slate-800">Live Executive Portfolio Summary</h1>
        <div className="text-sm text-slate-500 bg-white px-4 py-2 rounded-lg border border-slate-200 shadow-sm">
          Reporting Period: <span className="font-semibold text-slate-700">Live DB</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <StatCard title="Total Exposure (EAD)" value={formatCurrency(data.kpis.total_ead)} subtext="Live from DB" icon={<DollarSign size={24} />} trend="up" />
        <StatCard title="Total Provision (ECL)" value={formatCurrency(data.kpis.total_ecl)} subtext="Live from DB" icon={<AlertCircle size={24} />} trend="up" />
        <StatCard title="Portfolio Ave. PD" value={formatPct(data.kpis.avg_pd)} subtext="Live from DB" icon={<TrendingUp size={24} />} trend="up" />
        <StatCard title="Active Accounts" value={data.kpis.total_accounts.toLocaleString()} subtext="Live from DB" icon={<Users size={24} />} trend="safe" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200 lg:col-span-2">
          <h3 className="text-lg font-semibold text-slate-800 mb-6">ECL & PD Trend</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.trend_data} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorEcl" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="month" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <Tooltip contentStyle={{ backgroundColor: '#fff', borderRadius: '8px', border: '1px solid #e2e8f0' }} />
                <Area type="monotone" dataKey="ecl" stroke="#3b82f6" strokeWidth={3} fillOpacity={1} fill="url(#colorEcl)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
          <h3 className="text-lg font-semibold text-slate-800 mb-6">IFRS 9 Stage Distribution</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.stage_data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="name" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip cursor={{fill: 'transparent'}} />
                <Bar dataKey="value" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
