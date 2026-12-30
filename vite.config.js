import { defineConfig } from 'vite';
import { packedVectors } from './tools/vite-vectors.mjs';
import { linkedPublic } from './tools/vite-public.mjs';
import { preloadGame } from './tools/vite-preload.mjs';
import { plainScripts } from './tools/vite-ascii.mjs';
import { secondAddress } from './tools/vite-second.mjs';

export default defineConfig({
  build: { target: 'es2020', chunkSizeWarningLimit: 1200 },
  // (module worker: cars/models/worker.js)
  worker: { format: 'es' },
  server: { host: true, hmr: process.env.NO_HMR ? false : undefined },
  plugins: [linkedPublic(), packedVectors(), preloadGame(), plainScripts(), secondAddress()],
});
