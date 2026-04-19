<template>
  <div class="flex items-start justify-between mb-6">
    <div>
      <h1 class="text-2xl font-bold text-slate-800">
        <slot name="title">{{ title }}</slot>
      </h1>
      <p v-if="description" class="text-slate-500 text-sm mt-1">{{ description }}</p>
    </div>
    <slot name="actions" />
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title?: string;
  description?: string;
}>();
</script>
