<template>
  <div class="mb-3 border border-slate-200 rounded-xl p-4">
    <div class="flex items-start justify-between gap-2 mb-2">
      <p v-if="action" class="text-xs font-semibold text-primary uppercase tracking-wider">{{ action }}</p>
      <span v-if="owner" class="flex items-center gap-1 text-xs font-semibold px-2.5 py-1 rounded-full shrink-0" :class="ownerClass">
        <svg class="w-3 h-3" fill="currentColor" viewBox="0 0 24 24"><path d="M12 12c2.7 0 4.8-2.1 4.8-4.8S14.7 2.4 12 2.4 7.2 4.5 7.2 7.2 9.3 12 12 12zm0 2.4c-3.2 0-9.6 1.6-9.6 4.8v2.4h19.2v-2.4c0-3.2-6.4-4.8-9.6-4.8z"/></svg>
        {{ owner }}
      </span>
    </div>
    <p v-if="title" class="text-sm font-bold text-slate-800 mb-3">{{ title }}</p>
    <ol v-if="steps?.length" class="space-y-2">
      <li v-for="(step, i) in steps" :key="i" class="flex gap-3 text-sm text-slate-600">
        <span class="shrink-0 w-5 h-5 rounded-full bg-slate-100 text-slate-500 text-xs font-bold flex items-center justify-center mt-0.5">{{ i + 1 }}</span>
        <span>{{ step }}</span>
      </li>
    </ol>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps<{
  action?: string | null;
  owner?: string | null;
  title?: string | null;
  steps?: string[] | null;
}>();

const ownerClass = computed(() => {
  if (props.owner?.toLowerCase().includes('field')) return 'bg-green-100 text-green-700';
  return 'bg-purple-100 text-purple-700';
});
</script>
