import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { useRequestStore } from 'src/core/stores/request';
import { postAllTestStatisticsService } from 'src/core/services/testStatistics';
import { getErrorMessage } from 'src/core/utils/errorHandler';
import type { TestStatistic } from 'src/core/types/testStatistics';

export const useTestStatisticsStore = defineStore('testStatistics', () => {
  const request = useRequestStore();

  const allStats = ref<TestStatistic[]>([]);

  const loading = computed(() => request.loading['stats'] !== false);
  const error = computed(() => request.error['stats'] ?? null);

  let fetched = false;

  async function fetchAllTestStatistics() {
    if (fetched) return;
    fetched = true;
    request.setLoading('stats', true);
    try {
      allStats.value = await postAllTestStatisticsService();
    } catch (e) {
      request.setError('stats', getErrorMessage(e));
    } finally {
      request.setLoading('stats', false);
    }
  }

  return { loading, error, allStats, fetchAllTestStatistics };
});
