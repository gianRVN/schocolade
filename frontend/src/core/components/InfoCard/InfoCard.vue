<template>
  <div class="bg-slate-50 border border-slate-100 rounded-lg px-4 py-3">
    <p class="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{{ label }}</p>
    <p class="text-sm font-semibold text-slate-800">{{ value ?? '—' }}</p>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  label: string;
  value?: string | number | null;
}>();
</script>
