import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/tests/setup.js"],
    css: true,
    include: ["src/tests/**/*.{test,spec}.{js,jsx}"],
    exclude: ["src/tests/**", "src/main.jsx", "node_modules/**"],
    pool: "threads",
    minWorkers: 1,
    maxWorkers: 2,
    coverage: {
      provider: "v8",
      include: ["src/**/*.{js,jsx}"],
      exclude: [
        "src/tests/**",
        "src/main.jsx",
        "src/**/*.{png,jpg,jpeg,gif,webp,avif,svg}",
      ],
      reporter: ["text"],
    },
  },
});