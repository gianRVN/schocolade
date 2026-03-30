import { defineConfig } from 'vitest/config';
import vue from '@vitejs/plugin-vue';
import { fileURLToPath } from 'url';

export default defineConfig({
  test: {
    environment: 'jsdom',
    setupFiles: 'src/test-setup.ts',
    globals: true,
    // Uses Vitest default include: **/*.{test,spec}.?(c|m)[jt]s?(x)
  },
  resolve: {
    alias: {
      src: fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  plugins: [vue()],
});
