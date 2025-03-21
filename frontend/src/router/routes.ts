import { RouteRecordRaw } from 'vue-router';
import AppLayout from 'src/core/components/layouts/AppLayout.vue';

/**
 * Array of route objects.
 * Each route object represents a route in the application.
 * @type {RouteRecordRaw[]}
 */
const routes: RouteRecordRaw[] = [
  {
    name: 'index',
    path: '/',
    component: () => import('src/modules/index/IndexPage.vue'),
    meta: {
      title: 'Index',
      layout: AppLayout,
    },
  },
];

export default routes;
