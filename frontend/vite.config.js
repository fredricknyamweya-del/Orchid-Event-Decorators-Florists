import { defineConfig } from "vitest/config";
import { loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import { business, SITE_NAME } from "./src/data/business.js";
import { HOME_DESCRIPTION, HOME_TITLE } from "./src/seo/copy.js";

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => {
    const entities = {
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    };
    return entities[character];
  });
}

function seoFoundationPlugin(environmentSiteUrl) {
  let configuredSiteUrl = environmentSiteUrl;
  let isProductionBuild = false;
  const manifest = {
    name: SITE_NAME,
    short_name: SITE_NAME.split(" ")[0],
    start_url: "/",
    display: "standalone",
    background_color: "#f6f0e7",
    theme_color: "#f6f0e7",
    icons: [
      { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png" },
    ],
  };

  return {
    name: "orchid-seo-foundation",
    configResolved(config) {
      configuredSiteUrl =
        configuredSiteUrl?.trim().replace(/\/+$/, "") ||
        (config.command === "serve" ? "http://localhost:5173" : "");
      isProductionBuild = config.command === "build" && config.isProduction;
      if (isProductionBuild && !configuredSiteUrl) {
        console.error(
          "SEO CONFIGURATION ERROR: VITE_SITE_URL is missing for this production build.",
        );
      }
    },
    transformIndexHtml(html) {
      const siteUrl = configuredSiteUrl || "";
      const phoneLinks = business.phones
        .map(
          (phone) =>
            `<a href="${escapeHtml(phone.href)}">${escapeHtml(phone.international)}</a>`,
        )
        .join(" · ");
      const replacements = {
        __ORCHID_HOME_TITLE__: escapeHtml(HOME_TITLE),
        __ORCHID_HOME_DESCRIPTION__: escapeHtml(HOME_DESCRIPTION),
        __ORCHID_SITE_NAME__: escapeHtml(SITE_NAME),
        __ORCHID_SITE_URL__: escapeHtml(siteUrl),
        __ORCHID_ADDRESS__: `${escapeHtml(business.location)}<br />${escapeHtml(business.postalAddress)}`,
        __ORCHID_PHONE_LINKS__: phoneLinks,
        __ORCHID_EMAIL__: escapeHtml(business.email),
      };

      return Object.entries(replacements).reduce(
        (output, [placeholder, value]) => output.replaceAll(placeholder, value),
        html,
      );
    },
    configureServer(server) {
      server.middlewares.use("/site.webmanifest", (_request, response) => {
        response.setHeader("Content-Type", "application/manifest+json");
        response.end(JSON.stringify(manifest));
      });
    },
    generateBundle() {
      this.emitFile({
        type: "asset",
        fileName: "site.webmanifest",
        source: JSON.stringify(manifest, null, 2),
      });
    },
  };
}

export default defineConfig(({ mode }) => {
  const environment = loadEnv(mode, process.cwd(), "");

  return {
  plugins: [seoFoundationPlugin(environment.VITE_SITE_URL), react()],
  // Optional local proxy when VITE_API_URL is empty:
  // server: {
  //   proxy: {
  //     "/api": "http://localhost:8000",
  //     "/uploads": "http://localhost:8000",
  //   },
  // },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/tests/setup.js"],
    css: true,
    include: ["src/tests/**/*.{test,spec}.{js,jsx}"],
    exclude: ["src/main.jsx", "node_modules/**"],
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
  };
});