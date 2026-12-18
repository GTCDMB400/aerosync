import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  preview: {
    host: true,
    port: 5173,
    allowedHosts: ['aerosync.kkkkkkk.tech', 'localhost', '45.76.150.49', '.kkkkkkk.tech']
  },
  server: {
    host: true,
    port: 5173,
    allowedHosts: ['aerosync.kkkkkkk.tech', 'localhost', '45.76.150.49', '.kkkkkkk.tech'],
    // Thin API (root main.py) — same paths as docs/API.md
    proxy: {
      '/health': 'http://127.0.0.1:8000',
      '/auth': 'http://127.0.0.1:8000',
      '/athlete': 'http://127.0.0.1:8000',
      '/query': 'http://127.0.0.1:8000',
    },
  }
})
