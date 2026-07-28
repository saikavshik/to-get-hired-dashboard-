import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['referral-tree.png', 'pwa-icon.svg'],
      manifest: {
        name: 'Get Hired Command Center',
        short_name: 'Get Hired',
        description: 'Overall Approach dashboard — career pages, refs, outreach',
        theme_color: '#2b0e4a',
        background_color: '#faf7f2',
        display: 'standalone',
        start_url: '/',
        icons: [
          {
            src: '/pwa-icon.svg',
            sizes: '512x512',
            type: 'image/svg+xml',
            purpose: 'any maskable',
          },
        ],
      },
      workbox: {
        globPatterns: ['**/*.{js,css,html,json,png,svg}'],
        globIgnores: ['**/workspace/**', '**/cold-email/**'],
        maximumFileSizeToCacheInBytes: 3 * 1024 * 1024,
        runtimeCaching: [
          {
            urlPattern: /workspace-snapshot\.json/,
            handler: 'NetworkFirst',
            options: { cacheName: 'snapshot-cache', expiration: { maxEntries: 3 } },
          },
        ],
      },
    }),
  ],
  server: {
    port: 5175,
    open: true,
  },
});
