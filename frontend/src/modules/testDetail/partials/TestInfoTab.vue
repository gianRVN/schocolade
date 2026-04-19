<template>
  <div class="px-6 py-6 space-y-6">
    <p class="text-xs font-semibold text-slate-400 uppercase tracking-wider">Test Info</p>
    <Paragraph title="Short description" :value="detail.short_description" />
    <Paragraph title="Technical details" :value="detail.technical_details" />
    <Paragraph title="Background" :value="detail.background" />
    <Paragraph title="Exceptions" :value="detail.exceptions" />
  </div>
</template>

<script setup lang="ts">
import Paragraph from 'src/core/components/Paragraph/Paragraph.vue';
import type { TestDetail } from 'src/core/types/testDetails';

defineProps<{ detail: TestDetail }>();
</script>
