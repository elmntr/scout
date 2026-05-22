import { useState } from 'react';
import { useAccountStore } from '../store/accountStore';
import { useEmails } from '../hooks/useEmails';
import StatsBar from '../components/dashboard/StatsBar';
import FilterBar from '../components/dashboard/FilterBar';
import EmailList from '../components/dashboard/EmailList';

const Dashboard = () => {
  const activeAccountId = useAccountStore((state) => state.activeAccountId);
  const [filters, setFilters] = useState({ category: 'all', sort: 'priority', search: '' });

  const { data: emailData } = useEmails({
    account_id: activeAccountId || '',
    category: filters.category === 'all' ? undefined : filters.category,
    sort: filters.sort,
    search: filters.search
  });

  const stats = [
    { label: 'Scouted today', value: 12 },
    { label: 'Urgent', value: 2 },
    { label: 'Auto-labeled', value: 8 },
    { label: 'Spam/Promo', value: 2 }
  ];

  if (!activeAccountId) {
    return (
      <div className="h-full flex items-center justify-center p-8 text-center">
        <div className="max-w-xs">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Nothing here. Scout checked.</h2>
          <p className="text-sm text-gray-500 mb-6">Select an account in the sidebar to start scouting your inbox.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-8">
      <StatsBar stats={stats} />
      <FilterBar 
        onFilterChange={setFilters} 
        onScan={() => console.log('Scanning...')} 
      />
      <EmailList 
        emails={emailData?.items || []} 
        onEmailClick={(email) => console.log('Selected:', email)} 
      />
    </div>
  );
};

export default Dashboard;
