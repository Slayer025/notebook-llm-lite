import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],

  server: {
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },

    // ✅ Add this to allow ngrok host
    allowedHosts: [
      "subsystem-moonbeam-mutilated.ngrok-free.dev",
      // optionally, allow localhost for dev
      "localhost",
      "127.0.0.1",
    ],
  },
});