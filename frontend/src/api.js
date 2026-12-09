const API_BASE_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(
  /\/$/,
  "",
);
const TOKEN_KEY = "orchid-admin-token";

async function request(path, options = {}) {
  const headers = new Headers(options.headers || {});
  const token = window.sessionStorage.getItem(TOKEN_KEY);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    if (response.status === 401 && token) {
      window.sessionStorage.removeItem(TOKEN_KEY);
      if (window.location.pathname.startsWith("/admin")) {
        window.location.assign("/admin/login");
      }
    }
    let message = `Request failed (${response.status}).`;
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      // Use the status message when the server does not return JSON.
    }
    throw new Error(message);
  }
  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  login: (email, password) =>
    request("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  currentAdmin: () => request("/api/auth/me"),
  products: () => request("/api/products"),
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

export { API_BASE_URL, TOKEN_KEY };

export function productImageUrl(image) {
  if (!image || /^(https?:|data:|blob:)/i.test(image)) return image;
  return `${API_BASE_URL}${image.startsWith("/") ? "" : "/"}${image}`;
}