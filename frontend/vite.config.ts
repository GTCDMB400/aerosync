import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Proxy thin API paths to root main.py during local Vite dev.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/health': 'http://127.0.0.1:8000',
      '/auth': 'http://127.0.0.1:8000',
      '/athlete': 'http://127.0.0.1:8000',
      '/query': 'http://127.0.0.1:8000',
    },
  },
})
