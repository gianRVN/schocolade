import { defineStore, storeToRefs } from 'pinia';
import { ref, computed } from 'vue';
import { useRequestStore } from 'src/core/stores/request';
import { useAppStore } from 'src/core/stores/app';
import { postTestDetailReadService } from 'src/core/services/testDetails';
import type { TestDetail } from 'src/core/types/testDetails';

export const useTestDetailStore = defineStore('testDetail', () => {
  const request = useRequestStore();
  const { detailOptions } = storeToRefs(useAppStore());

  const detail = ref<TestDetail | null>(null);

  const loading = computed(() => request.loading['detail'] ?? true);
  const error = computed(() => request.error['detail'] ?? null);

  async function fetchDetail(testCode: string, profileVersion: string, queryProfile: string) {
    request.setLoading('detail', true);
    try {
      let testProfile = queryProfile;
      if (!testProfile && detailOptions.value) {
        const match = detailOptions.value.test_profiles.find((tp) => tp.versions.includes(profileVersion));
        if (match) {
          testProfile = match.test_profile;
        } else if (detailOptions.value.test_profiles.length > 0) {
          testProfile = detailOptions.value.test_profiles[0].test_profile;
        }
      }
      detail.value = await postTestDetailReadService({
        test_profile: testProfile,
        test_profile_version: profileVersion,
        test_code: testCode,
      });
    } catch {
      request.setError('detail', 'not-found');
    } finally {
      request.setLoading('detail', false);
    }
  }

  return { loading, error, detail, fetchDetail };
});
