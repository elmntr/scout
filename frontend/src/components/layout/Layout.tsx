import { Outlet, NavLink } from 'react-router-dom';
import AccountSwitcher from './AccountSwitcher';
import { useBotStatus } from '../../hooks/useBotStatus';
import { useAccounts } from '../../hooks/useAccounts';
import { useAccountStore } from '../../store/accountStore';

const Layout = () => {
  useAccounts(); // Initialize account fetching
  const { data: statusList } = useBotStatus();
  const activeAccountId = useAccountStore((state) => state.activeAccountId);
  
  const activeAccountStatus = statusList?.find(s => s.account_id === activeAccountId);
  const isPaused = activeAccountStatus?.paused ?? false;
  
  return (
    <div className="flex h-screen bg-[#F7F5F0]">
      {/* Sidebar */}
      <aside className="w-60 border-r border-gray-200 p-4 flex flex-col justify-between">
        <div>
          <h1 className="text-xl font-bold mb-8 px-2 text-[#FF5C2E]">Scout</h1>
          <AccountSwitcher />
          <nav className="space-y-1 mt-6">
            <NavLink to="/dashboard" className={({isActive}) => `block px-3 py-2 text-sm font-medium rounded-lg transition-colors ${isActive ? 'bg-[#FFE8E1] text-[#FF5C2E]' : 'text-gray-600 hover:bg-gray-100'}`}>Dashboard</NavLink>
            <NavLink to="/log" className={({isActive}) => `block px-3 py-2 text-sm font-medium rounded-lg transition-colors ${isActive ? 'bg-[#FFE8E1] text-[#FF5C2E]' : 'text-gray-600 hover:bg-gray-100'}`}>Log</NavLink>
            <NavLink to="/analytics" className={({isActive}) => `block px-3 py-2 text-sm font-medium rounded-lg transition-colors ${isActive ? 'bg-[#FFE8E1] text-[#FF5C2E]' : 'text-gray-600 hover:bg-gray-100'}`}>Analytics</NavLink>
            <NavLink to="/settings" className={({isActive}) => `block px-3 py-2 text-sm font-medium rounded-lg transition-colors ${isActive ? 'bg-[#FFE8E1] text-[#FF5C2E]' : 'text-gray-600 hover:bg-gray-100'}`}>Settings</NavLink>
          </nav>
        </div>
        
        <div className="px-2 text-[12px] text-gray-500 font-mono">
            <div className="flex items-center gap-2 mb-1">
                <div className={`w-1.5 h-1.25 rounded-full ${isPaused ? 'bg-gray-400' : 'bg-[#FF5C2E]'}`}></div>
                <span>{isPaused ? "Paused" : "Scouting every 5m"}</span>
            </div>
            {activeAccountStatus && (
              <div className="opacity-50 truncate max-w-full">
                {activeAccountStatus.email}
              </div>
            )}
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
