import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

export default defineConfig({
  // relative, so that it works at a site's root, under /app/, or in a desktop window
  base: './',
  plugins: [react()],
  test: { include: ['tests/[!.]*.test.ts'] },
});
