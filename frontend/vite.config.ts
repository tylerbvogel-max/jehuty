import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/agents': 'http://127.0.0.1:8001',
      '/project': 'http://127.0.0.1:8001',
      '/archives': 'http://127.0.0.1:8001',
      '/admin': 'http://127.0.0.1:8001',
      '/health': 'http://127.0.0.1:8001',
      '/neurons': 'http://127.0.0.1:8001',
      '/ws': {
        target: 'ws://127.0.0.1:8001',
        ws: true,
      },
    },
  },
})
