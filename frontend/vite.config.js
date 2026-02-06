import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import os from 'os'

// Get local network IP for proxy
function getLocalIP() {
  const interfaces = os.networkInterfaces()
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      // Skip internal (i.e. 127.0.0.1) and non-ipv4 addresses
      if (iface.family === 'IPv4' && !iface.internal) {
        // Prefer 10.x.x.x addresses for corporate networks
        if (iface.address.startsWith('10.')) {
          return iface.address
        }
      }
    }
  }
  // Fallback: return any non-internal IPv4
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      if (iface.family === 'IPv4' && !iface.internal) {
        return iface.address
      }
    }
  }
  return 'localhost'
}

const localIP = getLocalIP()
const backendURL = `http://${localIP}:3000`

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3001,
    host: true,
    proxy: {
      '/api': {
        target: backendURL,
        changeOrigin: true
      },
      '/ws': {
        target: backendURL.replace('http:', 'ws:'),
        ws: true
      }
    }
  }
})
