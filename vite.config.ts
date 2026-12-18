import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In local development, Science API requests (/api/science/... or /math-notes/api/science/...)
// are forwarded to the optional local Python Science server (default http://127.0.0.1:8472).
// Override the target with VITE_SCIENCE_API_TARGET if you run the server elsewhere.
const scienceTarget = process.env.VITE_SCIENCE_API_TARGET || "http://127.0.0.1:8472";
const stripPrefix = (path: string) => path.replace(/^(\/math-notes)?\/api\/science/, "") || "/";

const scienceProxy = {
  "/api/science": {
    target: scienceTarget,
    changeOrigin: true,
    rewrite: stripPrefix,
  },
  "/math-notes/api/science": {
    target: scienceTarget,
    changeOrigin: true,
    rewrite: stripPrefix,
  },
};

export default defineConfig({
  plugins: [react()],
  server: {
    host: "127.0.0.1",
    port: 5180,
    proxy: scienceProxy,
  },
  preview: {
    host: "127.0.0.1",
    port: 4180,
    proxy: scienceProxy,
  },
  test: {
    environment: "jsdom",
    setupFiles: "./src/test/setup.ts",
  },
});
