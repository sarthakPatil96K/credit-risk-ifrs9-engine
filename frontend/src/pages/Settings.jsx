import React, { useState } from 'react';
import { Settings as SettingsIcon, Save, Shield, Bell, Database, Key, Mail } from 'lucide-react';

const Settings = () => {
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState('system');
  
  const handleSave = () => {
    setSaving(true);
    setTimeout(() => setSaving(false), 1000);
  };

  // Helper component for rendering tabs dynamically
  const TabButton = ({ id, icon: Icon, label }) => (
    <div 
      onClick={() => setActiveTab(id)}
      className={`rounded-lg p-3 cursor-pointer flex items-center transition-colors ${
        activeTab === id 
          ? 'bg-white shadow-sm border border-slate-200 border-l-4 border-l-bank-primary font-medium text-bank-primary' 
          : 'bg-slate-50 hover:bg-slate-100 border border-transparent text-slate-600'
      }`}
    >
      <Icon size={18} className="mr-2" /> {label}
    </div>
  );

  return (
    <div className="space-y-6 max-w-5xl">
      <div className="flex items-center space-x-3">
        <SettingsIcon size={28} className="text-bank-primary" />
        <h1 className="text-2xl font-bold text-slate-800">Platform Settings</h1>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Left Column: Functional Navigation Tabs */}
        <div className="col-span-1 space-y-2">
          <TabButton id="system" icon={Database} label="System & DB" />
          <TabButton id="security" icon={Shield} label="Security & API Keys" />
          <TabButton id="alerts" icon={Bell} label="Alerts & Webhooks" />
        </div>

        {/* Right Column: Dynamic Configuration Forms */}
        <div className="col-span-1 md:col-span-2 space-y-6">
          
          {/* SYSTEM TAB CONTENT */}
          {activeTab === 'system' && (
            <>
              <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 animate-in fade-in duration-300">
                <h3 className="text-lg font-semibold text-slate-800 mb-4 border-b pb-2">Database Configuration</h3>
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">PostgreSQL Connection String</label>
                    <input type="password" defaultValue="postgresql://admin:********@db:5432/ifrs9_db" className="w-full border border-slate-300 rounded-lg p-2.5 bg-slate-50 text-slate-500" disabled />
                  </div>
                  <div className="flex items-center justify-between pt-2">
                    <div>
                      <h4 className="text-sm font-medium text-slate-700">Auto-Backup</h4>
                      <p className="text-xs text-slate-500">Perform daily snapshots of the model_outputs table.</p>
                    </div>
                    <label className="relative inline-flex items-center cursor-pointer">
                      <input type="checkbox" className="sr-only peer" defaultChecked />
                      <div className="w-11 h-6 bg-slate-200 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-bank-secondary"></div>
                    </label>
                  </div>
                </div>
              </div>
            </>
          )}

          {/* SECURITY TAB CONTENT */}
          {activeTab === 'security' && (
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 animate-in fade-in duration-300">
              <h3 className="text-lg font-semibold text-slate-800 mb-4 border-b pb-2">API Access Keys</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">FastAPI Bearer Token</label>
                  <div className="flex space-x-2">
                    <input type="password" defaultValue="sk_test_92b8d93jd83h..." className="flex-1 border border-slate-300 rounded-lg p-2.5 bg-slate-50 text-slate-500" disabled />
                    <button className="bg-slate-200 text-slate-700 px-4 py-2 rounded-lg hover:bg-slate-300 font-medium text-sm">Regenerate</button>
                  </div>
                  <p className="text-xs text-slate-400 mt-1">Used for authenticating external systems to the ECL calculation engine.</p>
                </div>
                <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 mt-4 flex items-start space-x-3">
                  <Key className="text-amber-600 mt-0.5" size={18} />
                  <div>
                    <h4 className="text-sm font-medium text-amber-800">Role-Based Access Control (RBAC)</h4>
                    <p className="text-xs text-amber-700 mt-1">RBAC is currently enforced at the Nginx reverse-proxy layer. Ensure your JWT tokens are configured correctly in your Identity Provider.</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ALERTS TAB CONTENT */}
          {activeTab === 'alerts' && (
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 animate-in fade-in duration-300">
              <h3 className="text-lg font-semibold text-slate-800 mb-4 border-b pb-2">Notifications & Webhooks</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Model Retraining Trigger (Airflow)</label>
                  <input type="text" defaultValue="http://airflow-webserver:8080/api/v1/dags/retrain_pd_model" className="w-full border border-slate-300 rounded-lg p-2.5" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Risk Alert Email Group</label>
                  <div className="relative">
                    <Mail className="absolute left-3 top-3 text-slate-400" size={18} />
                    <input type="email" defaultValue="risk-committee@enterprise.bank" className="w-full border border-slate-300 rounded-lg p-2.5 pl-10" />
                  </div>
                  <p className="text-xs text-slate-500 mt-1">Notifies when PSI drift exceeds 0.25 threshold.</p>
                </div>
              </div>
            </div>
          )}

          <div className="flex justify-end">
            <button 
              onClick={handleSave}
              disabled={saving}
              className="flex items-center space-x-2 bg-bank-primary hover:bg-blue-800 text-white px-6 py-2.5 rounded-lg font-medium transition-colors"
            >
              <Save size={18} />
              <span>{saving ? 'Saving...' : 'Save Configuration'}</span>
            </button>
          </div>

        </div>
      </div>
    </div>
  );
};

export default Settings;
