// @ts-check
import { defineConfig } from 'astro/config'

// Tauri dev server: fixed port 1420, must match src-tauri/tauri.conf.json devUrl
export default defineConfig({
  server: { port: 1420, strictPort: true },
  build: { outDir: 'dist' }
})
