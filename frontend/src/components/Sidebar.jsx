import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Briefcase, Activity, ShieldAlert, BarChart3, Settings } from 'lucide-react';

const Sidebar = () => {
  const menuItems = [
    { name: 'Dashboard', icon: <LayoutDashboard size={20} />, path: '/' },
    { name: 'Portfolio', icon: <Briefcase size={20} />, path: '/portfolio' },
    { name: 'Stress Testing', icon: <Activity size={20} />, path: '/stress-testing' },
    { name: 'IFRS 9 Engine', icon: <ShieldAlert size={20} />, path: '/ifrs9' },
    { name: 'Monitoring', icon: <BarChart3 size={20} />, path: '/monitoring' },
    { name: 'Settings', icon: <Settings size={20} />, path: '/settings' },
  ];

  return (
    <div className="w-64 bg-bank-dark text-slate-300 flex flex-col shadow-xl">
      <div className="p-6 flex items-center space-x-3 border-b border-slate-800">
        <div className="w-8 h-8 bg-bank-secondary rounded-lg flex items-center justify-center text-white font-bold">CR</div>
        <span className="text-lg font-bold text-white tracking-wide">Risk Platform</span>
      </div>
      <nav className="flex-1 py-6 px-4 space-y-2">
        {menuItems.map((item) => (
          <NavLink
            key={item.name}
            to={item.path}
            className={({ isActive }) =>
              `flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors duration-200 ${
                isActive ? 'bg-bank-primary text-white shadow-md' : 'hover:bg-slate-800 hover:text-white'
              }`
            }
          >
            {item.icon}
            <span className="font-medium">{item.name}</span>
          </NavLink>
        ))}
      </nav>
      <div className="p-6 border-t border-slate-800 text-xs text-slate-500 text-center">
        v1.0.0 Enterprise
      </div>
    </div>
  );
};

export default Sidebar;
