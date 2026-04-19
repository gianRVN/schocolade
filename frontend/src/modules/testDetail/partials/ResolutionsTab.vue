<template>
  <div class="px-6 py-6">
    <div class="flex items-center justify-between mb-4">
      <p class="text-xs font-semibold text-primary uppercase tracking-wider">Resolutions</p>
      <button @click="copyResolution" class="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-700 transition-colors">
        <svg class="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
        </svg>
        {{ copied ? 'Copied!' : 'Copy Text' }}
      </button>
    </div>

    <div v-if="!detail.resolution" class="text-sm text-slate-400 text-center py-8">No resolution available.</div>

    <template v-if="detail.resolution">
      <div v-if="detail.resolution.image_path" class="mb-6">
        <div class="grid grid-cols-3 gap-2">
          <img
            v-for="(src, i) in resolutionImages"
            :key="i"
            :src="src"
            class="w-full h-36 object-cover rounded-lg border border-slate-200"
            alt="Visual example"
          />
        </div>
        <p class="text-xs text-slate-400 text-center mt-2">(Visual example)</p>
      </div>

      <div v-if="detail.resolution.correction.length" class="mb-8">
        <h2 class="text-xl font-bold text-slate-900 mb-4">Correction</h2>
        <ListItem
          v-for="(item, i) in detail.resolution.correction" :key="i"
          :action="item.action" :owner="item.owner" :title="item.title" :steps="item.steps"
        />
      </div>

      <div v-if="detail.resolution.prevention.length">
        <h2 class="text-xl font-bold text-slate-900 mb-4">Prevention</h2>
        <ListItem
          v-for="(item, i) in detail.resolution.prevention" :key="i"
          :action="item.action" :owner="item.owner" :title="item.title" :steps="item.steps"
        />
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import ListItem from 'src/core/components/ListItem/ListItem.vue';
import type { TestDetail } from 'src/core/types/testDetails';

const props = defineProps<{ detail: TestDetail }>();

const copied = ref(false);

const resolutionImages = computed(() =>
  props.detail.resolution?.image_path
    ? props.detail.resolution.image_path.split(',').map((s) => s.trim())
    : []
);

async function copyResolution() {
  if (!props.detail.resolution) return;
  await navigator.clipboard.writeText(JSON.stringify(props.detail.resolution, null, 2));
  copied.value = true;
  setTimeout(() => { copied.value = false; }, 2000);
}
</script>
