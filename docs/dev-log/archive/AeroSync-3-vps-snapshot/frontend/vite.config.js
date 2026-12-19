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
    allowedHosts: ['aerosync.kkkkkkk.tech', 'localhost', '45.76.150.49', '.kkkkkkk.tech']
  }
})
