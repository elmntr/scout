import { useQuery } from '@tanstack/react-query';
import apiClient from '../api/client';
import type { BotStatus } from '../types';

export const useBotStatus = () => {
  return useQuery<BotStatus[], Error>({
    queryKey: ['botStatus'],
    queryFn: async () => {
      const { data } = await apiClient.get('/bot/status');
      return data;
    },
    refetchInterval: 30000, // Poll every 30s
  });
};
