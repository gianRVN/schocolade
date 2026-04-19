import { ref, computed, watch, onMounted } from 'vue';
import { useTestStatisticsStore } from 'src/core/stores/testStatistics';
import { useAppStore } from 'src/core/stores/app';
import { storeToRefs } from 'pinia';
import type { TestStatistic } from 'src/core/types/testStatistics.ts';

export type StatGroup = {
  test_code: string;
  rows: TestStatistic[];
  total: { plots: number; critical: number; high: number; medium: number; low: number };
};

function getRiskTotal(rows: TestStatistic[]) {
  let plots = 0, critical = 0, high = 0, medium = 0, low = 0;
  for (const r of rows) {
    plots += r.total_number_of_plots;
    critical += r.plots_with_critical_score ?? 0;
    high += r.plots_with_high_score ?? 0;
    medium += r.plots_with_medium_score ?? 0;
    low += r.plots_with_low_score ?? 0;
  }
  return { plots, critical, high, medium, low };
}

export function useTestStatistics() {
  const store = useTestStatisticsStore();
  const { loading, error, allStats } = storeToRefs(store);
  const { detailOptions } = storeToRefs(useAppStore());

  const dateFrom = ref('');
  const dateTo = ref('');
  const selectedVersion = ref('');
  const validationFilter = ref<'validated' | 'all'>('validated');

  const versionOptions = computed(() => {
    if (!detailOptions.value) return [];
    const options = [];
    for (const testProfile of detailOptions.value.test_profiles) {
      for (const v of testProfile.versions) {
        options.push({ value: v, label: `${v} ${testProfile.test_profile}`, test_profile: testProfile.test_profile });
      }
    }
    return options;
  });

  watch(versionOptions, (versions) => {
    if (versions.length > 0 && !selectedVersion.value) selectedVersion.value = versions[0].value;
  }, { immediate: true });

  const filteredGroups = computed((): StatGroup[] => {
    const rows = allStats.value.filter((each) =>
      (!dateFrom.value || each.date >= dateFrom.value) &&
      (!dateTo.value || each.date <= dateTo.value) &&
      (!selectedVersion.value || each.profile_version === selectedVersion.value) &&
      (validationFilter.value !== 'validated' || each.validated)
    );

    const groups: Record<string, TestStatistic[]> = {};
    for (const row of rows) {
      if (!groups[row.test_code]) groups[row.test_code] = [];
      groups[row.test_code].push(row);
    }

    const result: StatGroup[] = [];
    for (const [test_code, groupRows] of Object.entries(groups)) {
      result.push({ test_code, rows: groupRows, total: getRiskTotal(groupRows) });
    }
    result.sort((a, b) => b.total.critical - a.total.critical);
    return result;
  });

  const totals = computed(() => {
    const allRows = filteredGroups.value.flatMap((each) => each.rows);
    return getRiskTotal(allRows);
  });

  onMounted(() => store.fetchAllTestStatistics());

  return {
    loading, error, allStats,
    dateFrom, dateTo, selectedVersion, validationFilter,
    versionOptions, filteredGroups, totals,
  };
}
