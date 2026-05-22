import { useAccountStore } from '../../store/accountStore';

const AccountSwitcher = () => {
  const { accounts, activeAccountId, setActiveAccountId } = useAccountStore();
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const value = e.target.value;
    if (value === 'add') {
      window.location.href = `${apiBaseUrl}/accounts/connect`;
    } else {
      setActiveAccountId(value);
    }
  };

  const activeAccount = accounts.find(a => a.account_id === activeAccountId);

  return (
    <div className="px-2 relative group">
      <select 
        value={activeAccountId || ''} 
        onChange={handleChange}
        className="w-full bg-white border border-gray-200 rounded-lg p-2.5 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-[#FF5C2E]/20 focus:border-[#FF5C2E] transition-all cursor-pointer appearance-none pr-8 shadow-sm"
      >
        {!activeAccountId && <option value="" disabled>Select an account</option>}
        {accounts.map(acc => (
          <option key={acc.account_id} value={acc.account_id}>
            {acc.display_name}
          </option>
        ))}
        <hr className="my-1" />
        <option value="add">+ Add account</option>
      </select>
      <div className="absolute right-5 top-1/2 -translate-y-1/2 pointer-events-none text-gray-400 group-hover:text-[#FF5C2E] transition-colors">
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </div>
      {activeAccount && (
        <div 
          className="absolute left-[-4px] top-1/2 -translate-y-1/2 w-1 h-6 rounded-full" 
          style={{ backgroundColor: activeAccount.color || '#FF5C2E' }}
        />
      )}
    </div>
  );
};

export default AccountSwitcher;
