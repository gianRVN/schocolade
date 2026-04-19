<template>
  <div class="px-6 py-6">
    <p class="text-xs font-semibold text-primary uppercase tracking-wider mb-4">Severity Thresholds</p>

    <div class="border border-slate-200 rounded-xl overflow-hidden">
      <DataTable :columns="columns" :rows="rows" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import DataTable, { type Column } from 'src/core/components/DataTable/DataTable.vue';
import type { TestDetail } from 'src/core/types/testDetails';

const props = defineProps<{ detail: TestDetail }>();

const columns: Column[] = [
  { key: 'critical_score', label: 'Critical', headerClass: 'bg-red-100 text-red-700' },
  { key: 'high_score',     label: 'High',     headerClass: 'bg-orange-100 text-orange-700' },
  { key: 'medium_score',   label: 'Medium',   headerClass: 'bg-yellow-100 text-yellow-700' },
  { key: 'low_score',      label: 'Low',      headerClass: 'bg-green-100 text-green-700' },
];

const rows = computed(() => {
  const thresholds = props.detail.test_thresholds;
  const result: Record<string, any>[] = [];

  function thresholdRow(source: Record<string, any> | undefined) {
    return {
      critical_score: source?.critical_score?.description ?? '—',
      high_score:     source?.high_score?.description ?? '—',
      medium_score:   source?.medium_score?.description ?? '—',
      low_score:      source?.low_score?.description ?? '—',
    };
  }

  if (thresholds.universal) {
    result.push(thresholdRow(thresholds.universal));
  }

  if (thresholds.polygon || thresholds.geopoint) {
    result.push({ _label: 'Farmer ID is identical and:', _labelClass: 'text-center' });

    if (thresholds.polygon) {
      result.push({ _label: 'Polygon:' });
      result.push(thresholdRow(thresholds.polygon));
    }

    if (thresholds.geopoint) {
      result.push({ _label: 'Geopoint:' });
      result.push(thresholdRow(thresholds.geopoint));
    }
  }

  return result;
});
</script>
