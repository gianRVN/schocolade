import { createApp } from 'vue';

import App from 'src/App.vue';
import router from 'src/router';

export const app = createApp(App);

import 'src/css/tailwind.css';

app.use(router);

import { createPinia } from 'pinia';
app.use(createPinia());

app.mount('#app');
