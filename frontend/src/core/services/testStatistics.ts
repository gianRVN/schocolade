import { PaginationParams } from '../types/api';
import { DEFAULT_LIMIT, DEFAULT_OFFSET, post } from './api';
import type { TestStatisticResponse } from 'src/core/types/testStatistics.ts';

export const postTestStatisticsService = async (params: PaginationParams = {}) => {
  return post('/test_statistics', { offset: params.offset ?? DEFAULT_OFFSET, limit: params.limit ?? DEFAULT_LIMIT });
};

export const postAllTestStatisticsService = async () => {
  const firstFetchStats: TestStatisticResponse = await postTestStatisticsService({ offset: DEFAULT_OFFSET, limit: DEFAULT_LIMIT });
  const { total, data } = firstFetchStats;

  if (total <= DEFAULT_LIMIT) return data;

  const restFetchStats = Math.ceil((total - DEFAULT_LIMIT) / DEFAULT_LIMIT);
  const restStats = await Promise.all(
    Array.from({ length: restFetchStats }, (_, i) =>
      postTestStatisticsService({ offset: (i + 1) * DEFAULT_LIMIT, limit: DEFAULT_LIMIT })
    )
  );

  return [...data, ...restStats.flatMap((stat: TestStatisticResponse) => stat.data)];
};