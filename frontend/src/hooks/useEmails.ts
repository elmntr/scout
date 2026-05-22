import { useQuery } from '@tanstack/react-query';
import apiClient from '../api/client';
import type { EmailListResponse } from '../types';

interface EmailQueryParams {
  account_id: string;
  category?: string;
  sort?: string;
  order?: 'asc' | 'desc';
  search?: string;
  page_size?: number;
  cursor?: string;
}

export const useEmails = (params: EmailQueryParams) => {
  return useQuery<EmailListResponse, Error>({
    queryKey: ['emails', params],
    queryFn: async () => {
      const { data } = await apiClient.get(`/accounts/${params.account_id}/emails`, {
        params: {
          category: params.category,
          sort: params.sort,
          order: params.order,
          search: params.search,
          page_size: params.page_size,
          cursor: params.cursor
        }
      });
      return data;
    },
    enabled: !!params.account_id
  });
};
