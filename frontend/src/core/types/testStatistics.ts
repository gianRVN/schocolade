import { PaginationParams } from './api';

export type TestStatisticResponse = {
  data: TestStatistic[];
  total: number;
} & PaginationParams;

export type TestStatistic = {
  date: string;
  test_code: string;
  profile_version: string;
  total_number_of_plots: number;
  plots_with_critical_score: number | null;
  plots_with_high_score: number | null;
  plots_with_medium_score: number | null;
  plots_with_low_score: number | null;
  validated: boolean;
};
