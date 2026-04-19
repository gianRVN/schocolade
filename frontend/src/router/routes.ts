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

  // TODO: Add route for the test statistics overview page
  {
    name: 'statistics',
    path: '/statistics',
    component: () => import('src/modules/testStatistic/TestStatisticsPage.vue'),
    meta: { title: 'Test Statistics', layout: AppLayout },
  },

  // TODO: This is just a placeholder for the test detail page. Its up to you to implement as new page, drawer or other ways you see fit.
  {
    name: "test-detail",
    path: "/test/:testCode",
    component: () => import("src/modules/testDetail/TestDetailPage.vue"),
    meta: { title: "Test Detail", layout: AppLayout },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/statistics',
  },
];

export default routes;
