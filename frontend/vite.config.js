import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    host: "localhost",
    port: 5173,
    strictPort: false, // Allow fallback to next available port if 5173 is busy
    open: false, // Don't auto-open browser
    cors: true, // Enable CORS for localhost
    proxy: {
      // Proxy API requests to backend
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
  preview: {
    port: 5173,
  },
});
