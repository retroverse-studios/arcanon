import { defineConfig } from 'vite';

/** The welcome page, at the site's root. The table goes in app/ beside it, which `pnpm site` sees to. */
export default defineConfig({
  root: 'welcome',
  base: './',
  build: { outDir: '../site', emptyOutDir: true },
});
