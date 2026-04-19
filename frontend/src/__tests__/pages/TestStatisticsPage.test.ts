import { describe, it, expect, vi } from 'vitest';
import { mount } from '@vue/test-utils';
import { ref } from 'vue';
import TestStatisticsPage from 'src/modules/testStatistic/TestStatisticsPage.vue';

vi.mock('src/core/composables/useTestStatistics', () => ({
  useTestStatistics: () => ({
    loading: ref(false),
    error: ref(null),
    allStats: ref([]),
    dateFrom: ref(''),
    dateTo: ref(''),
    selectedVersion: ref('v1'),
    validationFilter: ref('validated'),
    versionOptions: ref([{ value: 'v1', label: 'v1 profile_a', test_profile: 'profile_a' }]),
    filteredGroups: ref([{ test_code: 'TC01', rows: [], total: { plots: 10, critical: 2, high: 1, medium: 3, low: 4 } }]),
    totals: ref({ plots: 10, critical: 2, high: 1, medium: 3, low: 4 }),
  }),
}));

const mockPush = vi.fn();

vi.mock('vue-router', () => ({
  useRoute: () => ({ params: {}, query: {} }),
  useRouter: () => ({ push: mockPush }),
}));

describe('TestStatisticsPage', () => {
  it('renders the page heading', () => {
    const wrapper = mount(TestStatisticsPage);
    expect(wrapper.text()).toContain('Test Statistics');
  });

  it('renders the test code from filtered groups', () => {
    const wrapper = mount(TestStatisticsPage);
    expect(wrapper.text()).toContain('TC01');
  });

  it('navigates to detail when arrow button is clicked', async () => {
    const wrapper = mount(TestStatisticsPage);
    await wrapper.find('button[title="View detail"]').trigger('click');
    expect(mockPush).toHaveBeenCalledWith(expect.objectContaining({
      name: 'test-detail',
      params: { testCode: 'TC01' },
    }));
  });
});
