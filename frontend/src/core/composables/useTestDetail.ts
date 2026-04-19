import { onMounted } from 'vue';
import { useTestDetailStore } from 'src/core/stores/testDetail';
import { storeToRefs } from 'pinia';

export function useTestDetail(
  testCode: string,
  profileVersion: string,
  queryProfile: string,
) {
  const store = useTestDetailStore();
  const { loading, error, detail } = storeToRefs(store);

  onMounted(() => store.fetchDetail(testCode, profileVersion, queryProfile));

  return { loading, error, detail };
}
