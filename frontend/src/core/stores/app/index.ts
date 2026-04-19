import { defineStore } from 'pinia';
import { postTestDetailOptionsService } from 'src/core/services/testDetails';
import { NavigationItemGroup } from 'src/core/types/app';
import type { TestDetailOptions } from 'src/core/types/testDetails';

type AppStore = {
  initialized: boolean;
  loading: boolean;
  navigationItemsGroup: NavigationItemGroup[];
  detailOptions: TestDetailOptions | null;
};

export const useAppStore = defineStore('app', {
  state: () =>
    ({
      initialized: false,
      loading: false,
      navigationItemsGroup: [],
      detailOptions: null,
    } as AppStore),

  actions: {
    async initialize(): Promise<boolean> {
      this.loading = true;
      await Promise.all([
        this.initializeNavigationItems(),
        this.loadDetailOptions(),
      ]);
      this.loading = false;
      this.initialized = true;
      return true;
    },

    async initializeNavigationItems() {
      this.navigationItemsGroup = [
        {
          items: [
            { name: 'index', route: { name: 'index' } },
            { name: 'statistics', route: { name: 'statistics' } },
          ],
          position: 'normal',
        },
      ];
    },

    async loadDetailOptions() {
      this.detailOptions = await postTestDetailOptionsService();
    },
  },
});
