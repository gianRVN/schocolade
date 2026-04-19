import { describe, it, expect, vi } from 'vitest';
import { mount } from '@vue/test-utils';
import { ref } from 'vue';
import TestDetailPage from 'src/modules/testDetail/TestDetailPage.vue';

const mockDetail = {
  test_code: 'TC01',
  test_name: 'Test One',
  test_group: 'Group A',
  geospatial_input: 'polygon',
  test_version: 'v1',
  risk_classification: 'High',
  threshold_specificity: 'Universal',
  short_description: 'Short desc',
  technical_details: null,
  background: null,
  exceptions: null,
  test_thresholds: { universal: null, polygon: null, geopoint: null },
  resolution: null,
};

vi.mock('src/core/composables/useTestDetail', () => ({
  useTestDetail: () => ({
    loading: ref(false),
    error: ref(null),
    detail: ref(mockDetail),
  }),
}));

const mockBack = vi.fn();

vi.mock('vue-router', () => ({
  useRoute: () => ({ params: { testCode: 'TC01' }, query: { profile_version: 'v1', test_profile: 'profile_a' } }),
  useRouter: () => ({ back: mockBack }),
}));

describe('TestDetailPage', () => {
  it('renders the test code and name', () => {
    const wrapper = mount(TestDetailPage);
    expect(wrapper.text()).toContain('TC01');
    expect(wrapper.text()).toContain('Test One');
  });

  it('renders the metadata cards', () => {
    const wrapper = mount(TestDetailPage);
    expect(wrapper.text()).toContain('Group A');
    expect(wrapper.text()).toContain('High');
  });

  it('goes back when close button is clicked', async () => {
    const wrapper = mount(TestDetailPage);
    await wrapper.find('button').trigger('click');
    expect(mockBack).toHaveBeenCalled();
  });
});
