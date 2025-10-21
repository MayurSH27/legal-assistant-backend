import { NavLink, Outlet } from 'react-router-dom';
import { Scale, MessageSquare, FileText, Image, History, Settings, Menu, X, User, LogOut } from 'lucide-react';
import { useState } from 'react';
import { useAuth } from '../context/AuthContext';

export default function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const { user, logout } = useAuth();

  const navItems = [
    { path: '/', icon: MessageSquare, label: 'Chat Assistant' },
    { path: '/documents', icon: FileText, label: 'Documents' },
    { path: '/photos', icon: Image, label: 'Photo Analysis' },
    { path: '/history', icon: History, label: 'History' },
  ];

  const handleLogout = async () => {
    await logout();
  };

  return (
    <div className="flex h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* Sidebar */}
      <aside
        className={`${
          sidebarOpen ? 'w-64' : 'w-20'
        } bg-gradient-to-b from-blue-900 to-indigo-900 text-white transition-all duration-300 flex flex-col shadow-2xl`}
      >
        {/* Header */}
        <div className="p-6 border-b border-blue-800">
          <div className="flex items-center justify-between">
            {sidebarOpen && (
              <div className="flex items-center gap-3">
                <Scale className="w-8 h-8" />
                <div>
                  <h1 className="font-bold text-lg">Legal AI</h1>
                  <p className="text-xs text-blue-300">Assistant v2</p>
                </div>
              </div>
            )}
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 hover:bg-blue-800 rounded-lg transition-colors"
            >
              {sidebarOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-2">
          {navItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                  isActive
                    ? 'bg-blue-600 shadow-lg'
                    : 'hover:bg-blue-800/50'
                }`
              }
            >
              <item.icon className="w-5 h-5" />
              {sidebarOpen && <span className="font-medium">{item.label}</span>}
            </NavLink>
          ))}
        </nav>

        {/* Footer */}
        <div className="p-4 border-t border-blue-800 space-y-2">
          {/* Profile Link */}
          <NavLink
            to="/profile"
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
                isActive ? 'bg-blue-600 shadow-lg' : 'hover:bg-blue-800/50'
              }`
            }
          >
            <User className="w-5 h-5" />
            {sidebarOpen && (
              <div className="flex-1 truncate">
                <span className="font-medium block">Profile</span>
                {user && (
                  <span className="text-xs text-blue-300 truncate block">
                    {user.first_name || user.email}
                  </span>
                )}
              </div>
            )}
          </NavLink>

          {/* Settings Link */}
          <NavLink
            to="/settings"
            className="flex items-center gap-3 px-4 py-3 hover:bg-blue-800/50 rounded-lg transition-colors"
          >
            <Settings className="w-5 h-5" />
            {sidebarOpen && <span className="font-medium">Settings</span>}
          </NavLink>

          {/* Logout Button */}
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-3 px-4 py-3 hover:bg-red-800/50 rounded-lg transition-colors text-left"
          >
            <LogOut className="w-5 h-5" />
            {sidebarOpen && <span className="font-medium">Logout</span>}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-hidden">
        <Outlet />
      </main>
    </div>
  );
}
