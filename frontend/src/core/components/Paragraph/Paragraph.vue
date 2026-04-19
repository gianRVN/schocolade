<template>
  <section v-if="value">
    <h2 class="text-lg font-bold text-slate-900 mb-2">{{ title }}</h2>
    <p class="text-sm text-slate-600 leading-relaxed whitespace-pre-wrap">{{ value }}</p>
  </section>
</template>

<script setup lang="ts">
defineProps<{
  title: string;
  value?: string | null;
}>();
</script>
