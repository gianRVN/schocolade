<template>
  <div class="flex items-center justify-center py-16 text-slate-400 text-sm">
    {{ message }}
  </div>
</template>

<script setup lang="ts">
defineProps<{ message: string }>();
</script>
