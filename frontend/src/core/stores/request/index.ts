import { defineStore } from 'pinia';
import { ref } from 'vue';

export const useRequestStore = defineStore('request', () => {
  const loading = ref<Record<string, boolean>>({});
  const error = ref<Record<string, string | null>>({});

  function setLoading(key: string, val: boolean) {
    loading.value[key] = val;
  }

  function setError(key: string, val: string | null) {
    error.value[key] = val;
  }

  return { loading, error, setLoading, setError };
});
