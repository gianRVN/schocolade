<template>
  <div class="py-4">
    <PageHeader>
      <template #title>
        <span v-if="detail">{{ detail.test_code }} - {{ detail.test_name }}</span>
        <span v-else-if="loading" class="text-slate-400 text-base font-normal">Loading…</span>
        <span v-else>{{ testCode }}</span>
      </template>
      <template #actions>
        <button
          @click="router.back()"
          class="p-1 rounded hover:bg-slate-100 transition-colors shrink-0 mt-1"
        >
          <span v-html="closeIcon" />
        </button>
      </template>
    </PageHeader>

    <div class="bg-white rounded-xl border border-slate-200 shadow-sm mx-auto">
      <div class="flex border-b border-slate-100 px-6">
        <button
          v-for="tab in tabs"
          :key="tab.id"
          @click="activeTab = tab.id"
          class="px-4 py-3 text-xs font-semibold uppercase tracking-wider transition-colors border-b-2 -mb-px"
          :class="activeTab === tab.id
            ? 'border-primary text-primary'
            : 'border-transparent text-slate-400 hover:text-slate-600'"
        >
          {{ tab.label }}
        </button>
      </div>

      <LoadingState v-if="loading" />

      <template v-else-if="detail">
        <div class="px-6 py-4 border-b border-slate-100 space-y-3">
          <div class="grid grid-cols-3 gap-3">
            <InfoCard label="Group" :value="detail.test_group" />
            <InfoCard label="Geospatial Input" :value="detail.geospatial_input" />
            <InfoCard label="Test Version" :value="detail.test_version" />
          </div>
          <div class="grid grid-cols-3 gap-3">
            <InfoCard label="Risk Classification" :value="detail.risk_classification" />
            <InfoCard label="Threshold Specificity" :value="detail.threshold_specificity" />
          </div>
        </div>

        <TestInfoTab v-if="activeTab === 'test-info'" :detail="detail" />
        <SeverityTab v-else-if="activeTab === 'severity'" :detail="detail" />
        <ResolutionsTab v-else-if="activeTab === 'resolutions'" :detail="detail" />
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue';
import closeIcon from 'src/assets/icons/close.svg?raw';
import { useRoute, useRouter } from 'vue-router';
import { useTestDetail } from 'src/core/composables/useTestDetail';
import PageHeader from 'src/core/components/PageHeader/PageHeader.vue';
import LoadingState from 'src/core/components/LoadingState/LoadingState.vue';
import InfoCard from 'src/core/components/InfoCard/InfoCard.vue';
import TestInfoTab from './partials/TestInfoTab.vue';
import SeverityTab from './partials/SeverityTab.vue';
import ResolutionsTab from './partials/ResolutionsTab.vue';

const route = useRoute();
const router = useRouter();

const testCode = route.params.testCode as string;
const profileVersion = route.query.profile_version as string;
const queryProfile = route.query.test_profile as string;

if (!testCode || !profileVersion) {
  router.replace({ name: 'statistics' });
}

const { loading, detail, error } = useTestDetail(testCode, profileVersion, queryProfile);

watch(error, (val) => {
  if (val) router.replace({ name: 'statistics' });
});

const activeTab = ref('test-info');

const tabs = [
  { id: 'test-info', label: 'Test Info' },
  { id: 'severity', label: 'Severity Thresholds' },
  { id: 'resolutions', label: 'Resolutions' },
];
</script>
