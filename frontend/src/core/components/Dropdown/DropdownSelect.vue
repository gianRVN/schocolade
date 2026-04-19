<template>
  <div>
    <label class="block text-xs font-semibold text-slate-500 uppercase tracking-wider mb-1">{{ label }}</label>
    <div class="flex items-center gap-2 bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-700 shadow-sm">
      <span v-if="icon" class="inline-flex w-4 h-4 shrink-0 text-slate-400" v-html="icon" />
      <select
        :value="modelValue"
        :disabled="disabled || options.length === 0"
        class="outline-none bg-transparent text-slate-700 text-sm appearance-none cursor-pointer pr-4 disabled:cursor-not-allowed disabled:text-slate-400"
        @change="emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
      >
        <option v-if="options.length === 0" value="" disabled>{{ placeholder }}</option>
        <option v-for="opt in options" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
      </select>
      <span class="inline-flex w-4 h-4 shrink-0 text-slate-400 pointer-events-none -ml-3" v-html="chevronDownIcon" />
    </div>
  </div>
</template>

<script setup lang="ts">
import chevronDownIcon from 'src/assets/icons/chevron-down.svg?raw';

defineProps<{
  label: string;
  modelValue: string;
  options: { value: string; label: string }[];
  disabled?: boolean;
  icon?: string;
  placeholder?: string;
}>();

const emit = defineEmits<{
  'update:modelValue': [value: string];
}>();
</script>
