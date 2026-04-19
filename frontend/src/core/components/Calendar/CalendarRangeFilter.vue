<template>
  <div>
    <label class="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">Date Range</label>
    <div class="flex items-center gap-2 bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-700 shadow-sm">
      <span class="inline-flex w-4 h-4 shrink-0 text-slate-400" v-html="calendarIcon" />
      <input
        type="date"
        :value="from"
        :disabled="disabled"
        class="outline-none bg-transparent text-slate-700 text-sm"
        @input="emit('update:from', ($event.target as any).value)"
      />
      <span class="text-slate-400">-</span>
      <input
        type="date"
        :value="to"
        :disabled="disabled"
        class="outline-none bg-transparent text-slate-700 text-sm"
        @input="emit('update:to', ($event.target as any).value)"
      />
      <span class="inline-flex w-4 h-4 shrink-0 text-slate-400" v-html="chevronDownIcon" />
    </div>
  </div>
</template>

<script setup lang="ts">
import calendarIcon from 'src/assets/icons/calendar.svg?raw';
import chevronDownIcon from 'src/assets/icons/chevron-down.svg?raw';

defineProps<{
  from: string;
  to: string;
  disabled?: boolean;
}>();

const emit = defineEmits<{
  'update:from': [value: string];
  'update:to': [value: string];
}>();
</script>
