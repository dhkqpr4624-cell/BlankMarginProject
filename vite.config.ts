import { defineConfig } from 'vite';
// base './' keeps every URL relative, so the build works from any GitHub Pages sub-path.
export default defineConfig({ base: './', build: { target: 'es2022', chunkSizeWarningLimit: 1500, assetsInlineLimit: 0 } });
