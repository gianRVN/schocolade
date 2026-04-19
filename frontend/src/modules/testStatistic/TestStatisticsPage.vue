<template>
  <div class="py-4">
    <PageHeader
      title="Test Statistics"
      description="Overview of test results grouped by test code, with total plots and risk levels."
    />

    <div class="flex items-end gap-4 mb-6" :class="{ 'opacity-50 pointer-events-none': loading }">
      <CalendarRangeFilter
        :from="dateFrom"
        :to="dateTo"
        :disabled="loading"
        @update:from="dateFrom = $event"
        @update:to="dateTo = $event"
      />
      <DropdownSelect
        label="Profile Version"
        :model-value="selectedVersion"
        :options="versionOptions"
        :disabled="loading"
        :icon="documentIcon"
        placeholder="No version available"
        @update:model-value="selectedVersion = $event"
      />

      <DropdownSelect
        label="Results"
        :model-value="validationFilter"
        :options="[{ value: 'validated', label: 'Validated only' }, { value: 'all', label: 'All results' }]"
        :disabled="loading"
        @update:model-value="validationFilter = $event as 'validated' | 'all'"
      />
    </div>

    <div class="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
      <LoadingState v-if="loading" />
      <ErrorState v-else-if="error" :message="error" />
      <EmptyState
        v-else-if="filteredGroups.length === 0"
        :message="allStats.length === 0 ? 'No data available.' : 'No data matches the selected filters.'"
      />

      <StatisticsTable
        v-else
        :groups="pagedGroups"
        :totals="totals"
        :total-records="allStats.length"
        :current-page="currentPage"
        :total-pages="totalPages"
        @go-to-detail="goToDetail"
        @update:current-page="currentPage = $event"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import documentIcon from 'src/assets/icons/document.svg?raw';

import PageHeader from 'src/core/components/PageHeader/PageHeader.vue';
import LoadingState from 'src/core/components/LoadingState/LoadingState.vue';
import ErrorState from 'src/core/components/ErrorState/ErrorState.vue';
import EmptyState from 'src/core/components/EmptyState/EmptyState.vue';
import CalendarRangeFilter from 'src/core/components/Calendar/CalendarRangeFilter.vue';
import DropdownSelect from 'src/core/components/Dropdown/DropdownSelect.vue';
import StatisticsTable from './partials/StatisticsTable.vue';
import { useTestStatistics } from 'src/core/composables/useTestStatistics';
import type { StatGroup } from 'src/core/composables/useTestStatistics';

import { ref, computed, watch } from 'vue';
import { useRouter } from 'vue-router';

const GROUPS_PER_PAGE = 10;

const router = useRouter();

const {
  loading,
  error,
  allStats,
  dateFrom,
  dateTo,
  selectedVersion,
  validationFilter,
  versionOptions,
  filteredGroups,
  totals,
} = useTestStatistics();

const currentPage = ref(1);
const totalPages = computed(() => Math.ceil(filteredGroups.value.length / GROUPS_PER_PAGE));
const pagedGroups = computed(() =>
  filteredGroups.value.slice((currentPage.value - 1) * GROUPS_PER_PAGE, currentPage.value * GROUPS_PER_PAGE)
);

watch(filteredGroups, () => { currentPage.value = 1; });

function goToDetail(group: StatGroup) {
  const matched = versionOptions.value.find((option) => option.value === selectedVersion.value);
  router.push({
    name: 'test-detail',
    params: { testCode: group.test_code },
    query: {
      profile_version: selectedVersion.value,
      test_profile: matched ? matched.test_profile : '',
    },
  });
}
</script>
