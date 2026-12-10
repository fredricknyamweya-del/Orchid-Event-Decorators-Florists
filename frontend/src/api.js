const API_BASE_URL = (
  import.meta.env.VITE_API_URL || "http://localhost:8000"
).replace(/\/$/, "");
const TOKEN_KEY = "orchid-admin-token";
const DEMO_TOKEN_PREFIX = "orchid-demo:";
const DEMO_AUTH_ENABLED = import.meta.env.VITE_DEMO_AUTH !== "false";

async function request(path, options = {}) {
  const headers = new Headers(options.headers || {});
  const token = window.sessionStorage.getItem(TOKEN_KEY);
  if (token && !token.startsWith(DEMO_TOKEN_PREFIX)) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  } catch (error) {
    if (error?.name === "AbortError") throw error;
    throw new Error(
      `Could not connect to the server at ${API_BASE_URL}. Check that the backend is running and try again.`,
    );
  }

  let responseText = "";
  try {
    if (response.status !== 204) responseText = await response.text();
  } catch {
    throw new Error("The server response could not be read. Please try again.");
  }
  let body = null;
  if (responseText) {
    try {
      body = JSON.parse(responseText);
    } catch {
      if (response.ok) {
        throw new Error("The server returned an invalid response. Please try again.");
      }
    }
  }

  if (!response.ok) {
    if (response.status === 401 && token) {
      window.sessionStorage.removeItem(TOKEN_KEY);
      if (window.location.pathname.startsWith("/admin")) {
        window.location.assign("/admin/login");
      }
    }
    throw new Error(
      typeof body?.detail === "string"
        ? body.detail
        : `Request failed (${response.status}). Please try again.`,
    );
  }
  if (response.status === 204) return null;
  return body;
}

export const api = {
  login: async (email, password) => {
    if (DEMO_AUTH_ENABLED) {
      const normalizedEmail = email.trim().toLowerCase();
      if (!normalizedEmail || !password) {
        throw new Error("Enter your email address and password to sign in.");
      }
      return {
        access_token: `${DEMO_TOKEN_PREFIX}${encodeURIComponent(normalizedEmail)}`,
      };
    }
    return request("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
  },
  currentAdmin: (options) => {
    const token = window.sessionStorage.getItem(TOKEN_KEY);
    if (token?.startsWith(DEMO_TOKEN_PREFIX)) {
      try {
        return Promise.resolve({
          email: decodeURIComponent(token.slice(DEMO_TOKEN_PREFIX.length)),
        });
      } catch {
        return Promise.reject(
          new Error("The local demo session is invalid. Please sign in again."),
        );
      }
    }
    return request("/api/auth/me", options);
  },
  products: async (options) => {
    const products = await request("/api/products", options);
    if (!Array.isArray(products)) {
      throw new Error("The server returned an invalid product catalogue.");
    }
    return products;
  },
  createProduct: (product) =>
    request("/api/products", { method: "POST", body: JSON.stringify(product) }),
  updateProduct: (id, product) =>
    request(`/api/products/${encodeURIComponent(id)}`, {
      method: "PUT",
      body: JSON.stringify(product),
    }),
  deleteProduct: (id) =>
    request(`/api/products/${encodeURIComponent(id)}`, { method: "DELETE" }),
  uploadImage: (file) => {
    const body = new FormData();
    body.append("image", file);
    return request("/api/products/images", { method: "POST", body });
  },
};

export { API_BASE_URL, DEMO_AUTH_ENABLED, TOKEN_KEY };

export function productImageUrl(image) {
  if (!image || /^(https?:|data:|blob:)/i.test(image)) return image;
  if (image.startsWith("/images/")) return image;
  return `${API_BASE_URL}${image.startsWith("/") ? "" : "/"}${image}`;
}
