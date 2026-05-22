import { useQuery } from '@tanstack/react-query';
import { useEffect } from 'react';
import apiClient from '../api/client';
import { useAccountStore } from '../store/accountStore';
import type { Account } from '../types';

export const useAccounts = () => {
  const { setAccounts, activeAccountId, setActiveAccountId } = useAccountStore();

  const query = useQuery<Account[], Error>({
    queryKey: ['accounts'],
    queryFn: async () => {
      const { data } = await apiClient.get('/accounts');
      return data;
    },
  });

  useEffect(() => {
    if (query.data) {
      setAccounts(query.data);
      // Auto-select first account if none selected
      if (!activeAccountId && query.data.length > 0) {
        setActiveAccountId(query.data[0].account_id);
      }
    }
  }, [query.data, setAccounts, activeAccountId, setActiveAccountId]);

  return query;
};
