<template>
  <DataTable
    :columns="columns"
    :rows="rows"
    :group-separator="true"
    :total-records="totalRecords"
    :current-page="currentPage"
    :total-pages="totalPages"
    @update:current-page="emit('update:currentPage', $event)"
  >
    <template #cell-plots="{ value }">
      {{ value.toLocaleString() }}
    </template>

    <template #cell-critical="{ value }">
      <span class="inline-flex items-center justify-center min-w-[2rem] px-2 py-1 rounded text-xs font-bold bg-red-500 text-white">{{ value }}</span>
    </template>

    <template #cell-high="{ value }">
      <span class="inline-flex items-center justify-center min-w-[2rem] px-2 py-1 rounded text-xs font-bold bg-orange-400 text-white">{{ value }}</span>
    </template>

    <template #cell-medium="{ value }">
      <span class="inline-flex items-center justify-center min-w-[2rem] px-2 py-1 rounded text-xs font-bold bg-yellow-400 text-white">{{ value }}</span>
    </template>

    <template #cell-low="{ value }">
      <span class="inline-flex items-center justify-center min-w-[2rem] px-2 py-1 rounded text-xs font-bold bg-primary text-white">{{ value }}</span>
    </template>

    <template #actions="{ row }">
      <button
        class="inline-flex items-center justify-center w-7 h-7 rounded-md text-slate-400 hover:text-slate-700 hover:bg-slate-100 transition-colors"
        title="View detail"
        @click="emit('go-to-detail', row as any)"
      >
        <span class="inline-flex w-4 h-4" v-html="arrowRightIcon" />
      </button>
    </template>

    <template #footer>
      <td class="px-6 py-4 text-xs font-bold text-slate-600 uppercase tracking-wider">Aggregated Totals</td>
      <td class="px-4 py-4 text-center font-bold text-slate-700">{{ totals.plots.toLocaleString() }}</td>
      <td class="px-4 py-4 text-center font-bold text-red-500">{{ totals.critical }}</td>
      <td class="px-4 py-4 text-center font-bold text-orange-400">{{ totals.high }}</td>
      <td class="px-4 py-4 text-center font-bold text-slate-500">{{ totals.medium }}</td>
      <td class="px-4 py-4 text-center font-bold text-primary">{{ totals.low }}</td>
      <td></td>
    </template>
  </DataTable>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import arrowRightIcon from 'src/assets/icons/arrow-right.svg?raw';
import DataTable from 'src/core/components/DataTable/DataTable.vue';
import type { StatGroup } from 'src/core/composables/useTestStatistics';

const columns = [
  { key: 'test_code', label: 'Test Code', align: 'left' as const },
  { key: 'plots', label: 'Total Plots' },
  { key: 'critical', label: 'Critical' },
  { key: 'high', label: 'High' },
  { key: 'medium', label: 'Medium' },
  { key: 'low', label: 'Low' },
];

const props = defineProps<{
  groups: StatGroup[];
  totals: { plots: number; critical: number; high: number; medium: number; low: number };
  totalRecords: number;
  currentPage: number;
  totalPages: number;
}>();

const rows = computed(() =>
  props.groups.map((risk) => ({
    test_code: risk.test_code,
    plots: risk.total.plots,
    critical: risk.total.critical,
    high: risk.total.high,
    medium: risk.total.medium,
    low: risk.total.low,
    _group: risk,
  }))
);

const emit = defineEmits<{
  'go-to-detail': [group: StatGroup];
  'update:currentPage': [page: number];
}>();
</script>
