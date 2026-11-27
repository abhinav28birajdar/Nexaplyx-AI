import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [
    react(),
    {
      name: 'desktop-dev-csp',
      apply: 'serve',
      transformIndexHtml(html) {
        return html.replace("default-src 'self';", "default-src 'self'; script-src 'self' 'unsafe-inline';")
      },
    },
  ],
  base: './',
})
