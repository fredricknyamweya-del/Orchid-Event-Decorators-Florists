const configuredApiUrl = import.meta.env.VITE_API_URL;
// Vite development default; an empty configured value intentionally means same-origin.
const API_BASE_URL = (
  configuredApiUrl === undefined
    ? "http://localhost:8000"
    : String(configuredApiUrl).trim().replace(/\/+$/, "")
);
const TOKEN_KEY = "orchid-admin-token";
const DEMO_TOKEN_PREFIX = "orchid-demo:";
const DEMO_AUTH_ENABLED = import.meta.env.DEV && import.meta.env.VITE_DEMO_AUTH !== "false";
const REQUEST_TIMEOUT_MS = 15000;
const SESSION_EXPIRED_EVENT = "orchid-admin-session-expired";

/** @typedef {{field: string, message: string}} FieldError */

export class ApiError extends Error {
  /**
   * @param {{status: number, code?: string, message: string, fieldErrors?: FieldError[], retryAfter?: number|null}} details
   */
  constructor({ status, code = "api_error", message, fieldErrors = [], retryAfter = null }) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.fieldErrors = fieldErrors;
    this.retryAfter = retryAfter;
  }
}

function absoluteUrl(path) {
  return new URL(path, window.location.origin).href;
}

function apiOrigin() {
  return new URL(absoluteUrl(API_BASE_URL || "/")).origin;
}

function requestUrl(path) {
  if (API_BASE_URL) return new URL(`${API_BASE_URL}${path}`, window.location.origin).href;
  return new URL(path, window.location.origin).href;
}

function delay(milliseconds) {
  return new Promise((resolve) => window.setTimeout(resolve, milliseconds));
}

function retrySeconds(response, body) {
  const header = response.headers?.get("Retry-After");
  if (header) {
    const seconds = Number(header);
    if (Number.isFinite(seconds)) return Math.max(0, Math.ceil(seconds));
    const date = Date.parse(header);
    if (!Number.isNaN(date)) return Math.max(0, Math.ceil((date - Date.now()) / 1000));
  }
  const bodyRetry = body?.retryAfter ?? body?.retry_after;
  if (Number.isFinite(Number(bodyRetry))) return Math.max(0, Math.ceil(Number(bodyRetry)));
  return null;
}

function friendlyMessage(status, path, body, retryAfter) {
  if (status === 401) {
    return path === "/api/auth/login"
      ? "Incorrect email or password"
      : "Session expired. Please sign in again.";
  }
  if (status === 409) return "That id already exists.";
  if (status === 413) return "The image is too large. The maximum size is 5 MB.";
  if (status === 415) return "Unsupported image type. Use JPEG, PNG, WebP, or GIF.";
  if (status === 422) return "Please fix the highlighted fields.";
  if (status === 429) {
    return retryAfter
      ? `Too many attempts. Please wait ${retryAfter} second${retryAfter === 1 ? "" : "s"} and try again.`
      : "Too many attempts. Please wait and try again.";
  }

  const nested = body?.error;
  if (typeof nested?.message === "string") return nested.message;
  if (typeof body?.detail === "string") return body.detail;
  if (typeof body?.message === "string") return body.message;

  const messages = {
    400: "The request could not be processed.",
    404: "The requested resource was not found.",
  };
  return messages[status] || `Request failed (${status}). Please try again.`;
}

function fieldErrors(body) {
  const details = body?.error?.details;
  if (!Array.isArray(details)) return [];
  return details
    .filter((detail) => detail && typeof detail.field === "string" && typeof detail.message === "string")
    .map((detail) => ({ field: detail.field, message: detail.message }));
}

/**
 * Makes an API request and normalizes failures.
 * @param {string} path
 * @param {RequestInit & {admin?: boolean}} [options]
 * @returns {Promise<any>}
 */
async function request(path, options = {}) {
  const { admin = false, signal: externalSignal, ...fetchOptions } = options;
  const url = requestUrl(path);
  const headers = new Headers(fetchOptions.headers || {});
  const token = window.sessionStorage.getItem(TOKEN_KEY);
  if (token && !token.startsWith(DEMO_TOKEN_PREFIX) && new URL(url).origin === apiOrigin()) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (fetchOptions.body && !(fetchOptions.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const controller = new AbortController();
  const abortFromExternalSignal = () => controller.abort(externalSignal?.reason);
  if (externalSignal?.aborted) controller.abort(externalSignal.reason);
  externalSignal?.addEventListener("abort", abortFromExternalSignal, { once: true });
  const timeout = window.setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  let response;
  const attempts = fetchOptions.method && String(fetchOptions.method).toUpperCase() !== "GET" ? 1 : 2;

  try {
    for (let attempt = 0; attempt < attempts; attempt += 1) {
      try {
        response = await fetch(url, {
          ...fetchOptions,
          headers,
          credentials: "include",
          signal: controller.signal,
        });
        break;
      } catch (error) {
        if (controller.signal.aborted || error?.name === "AbortError") throw error;
        if (attempt < attempts - 1) await delay(250);
        else throw error;
      }
    }
  } catch (error) {
    if (error?.name === "AbortError" && externalSignal?.aborted) throw error;
    throw new ApiError({
      status: 0,
      code: "network_error",
      message: "Cannot reach the server. Check that the backend is running and try again.",
    });
  } finally {
    window.clearTimeout(timeout);
    externalSignal?.removeEventListener("abort", abortFromExternalSignal);
  }

  if (!response) {
    throw new ApiError({
      status: 0,
      code: "network_error",
      message: "Cannot reach the server. Check that the backend is running and try again.",
    });
  }

  if (response.status === 204) return null;

  let responseText = "";
  try {
    responseText = await response.text();
  } catch {
    throw new ApiError({
      status: response.status,
      code: "invalid_response",
      message: "The server response could not be read. Please try again.",
    });
  }

  let body = null;
  if (responseText) {
    try {
      body = JSON.parse(responseText);
    } catch {
      if (response.ok) {
        throw new ApiError({
          status: response.status,
          code: "invalid_json",
          message: "The server returned an invalid response. Please try again.",
        });
      }
    }
  }

  if (!response.ok) {
    const retryAfter = retrySeconds(response, body);
    const code = body?.error?.code || body?.code || `http_${response.status}`;
    const message = friendlyMessage(response.status, path, body, retryAfter);

    if (response.status === 401 && admin) {
      window.sessionStorage.removeItem(TOKEN_KEY);
      window.dispatchEvent(new CustomEvent(SESSION_EXPIRED_EVENT, {
        detail: { message: "Session expired. Please sign in again." },
      }));
    }

    throw new ApiError({
      status: response.status,
      code,
      message,
      fieldErrors: fieldErrors(body),
      retryAfter,
    });
  }

  if (!responseText) return null;
  if (body === null) {
    throw new ApiError({
      status: response.status,
      code: "invalid_json",
      message: "The server returned an invalid response. Please try again.",
    });
  }
  return body;
}

export const api = {
  /** @param {string} email @param {string} password @returns {Promise<{access_token: string, token_type?: string}>} */
  logout: () => request("/api/auth/logout", { method: "POST" }),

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

  /** @param {RequestInit & {signal?: AbortSignal}} [options] @returns {Promise<{email: string}>} */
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
    return request("/api/auth/me", { ...options, admin: true });
  },

  /** @param {RequestInit & {signal?: AbortSignal}} [options] @returns {Promise<Array<any>>} */
  listProducts: async (options) => {
    const products = await request("/api/products", { ...options, method: "GET" });
    if (!Array.isArray(products)) {
      throw new ApiError({
        status: 200,
        code: "invalid_response",
        message: "The server returned an invalid product catalogue.",
      });
    }
    return products;
  },

  /** @param {RequestInit & {signal?: AbortSignal}} [options] @returns {Promise<Array<any>>} */
  products: (options) => api.listProducts(options),

  /** @param {Object<string, any>} product @returns {Promise<Object<string, any>>} */
  createProduct: (product) =>
    request("/api/products", { method: "POST", admin: true, body: JSON.stringify(product) }),

  /** @param {string} id @param {Object<string, any>} product @returns {Promise<Object<string, any>>} */
  updateProduct: (id, product) =>
    request(`/api/products/${encodeURIComponent(id)}`, {
      method: "PUT",
      admin: true,
      body: JSON.stringify(product),
    }),

  /** @param {string} id @returns {Promise<null>} */
  deleteProduct: (id) =>
    request(`/api/products/${encodeURIComponent(id)}`, { method: "DELETE", admin: true }),

  /** @returns {Promise<Array<any>>} */
  listReviews: async (options) => {
    const reviews = await request("/api/reviews", { ...options, method: "GET" });
    if (!Array.isArray(reviews)) {
      throw new ApiError({
        status: 200,
        code: "invalid_response",
        message: "The server returned an invalid review list.",
      });
    }
    return reviews;
  },

  /** @param {{name: string, rating: number, comment: string}} review */
  submitReview: (review) =>
    request("/api/reviews", { method: "POST", body: JSON.stringify(review) }),

  /** @returns {Promise<Array<any>>} */
  adminReviews: (options) =>
    request("/api/reviews/admin", { ...options, method: "GET", admin: true }),

  /** @param {number} id @param {"approved"|"rejected"} status */
  moderateReview: (id, status) =>
    request(`/api/reviews/${encodeURIComponent(id)}`, {
      method: "PATCH",
      admin: true,
      body: JSON.stringify({ status }),
    }),

  /** @param {Object<string, any>} inquiry */
  submitInquiry: (inquiry) =>
    request("/api/inquiries", { method: "POST", body: JSON.stringify(inquiry) }),

  /** @returns {Promise<Array<any>>} */
  adminInquiries: (options) =>
    request("/api/inquiries/admin", { ...options, method: "GET", admin: true }),

  /** @param {number} id @param {string} status */
  updateInquiryStatus: (id, status) =>
    request(`/api/inquiries/${encodeURIComponent(id)}`, {
      method: "PATCH",
      admin: true,
      body: JSON.stringify({ status }),
    }),

  /** @returns {Promise<Array<{name: string, fee_kes: number|null}>>} */
  deliveryAreas: (options) =>
    request("/api/orders/delivery-areas", { ...options, method: "GET" }),

  /** @param {Object<string, any>} order */
  submitOrder: (order) =>
    request("/api/orders", { method: "POST", body: JSON.stringify(order) }),

  /** @returns {Promise<Array<any>>} */
  adminOrders: (options) =>
    request("/api/orders/admin", { ...options, method: "GET", admin: true }),

  /** @param {number} id @param {string} status */
  updateOrderStatus: (id, status) =>
    request(`/api/orders/${encodeURIComponent(id)}`, {
      method: "PATCH",
      admin: true,
      body: JSON.stringify({ status }),
    }),

  /** @param {File} file @returns {Promise<{image: string}>} */
  uploadProductImage: (file) => {
    const body = new FormData();
    body.append("image", file);
    return request("/api/products/images", { method: "POST", admin: true, body });
  },

  /** @param {File} file @returns {Promise<{image: string}>} */
  uploadImage: (file) => api.uploadProductImage(file),

  /** @returns {Promise<{status: string}>} */
  health: () => request("/health", { method: "GET" }),

  /** @param {RequestInit & {signal?: AbortSignal}} [options] @returns {Promise<{email: string}>} */
  getMe: (options) => {
    const token = window.sessionStorage.getItem(TOKEN_KEY);
    if (token?.startsWith(DEMO_TOKEN_PREFIX)) {
      try {
        return Promise.resolve({
          email: decodeURIComponent(token.slice(DEMO_TOKEN_PREFIX.length)),
        });
      } catch {
        return Promise.reject(new ApiError({
          status: 401,
          code: "invalid_demo_session",
          message: "The local demo session is invalid. Please sign in again.",
        }));
      }
    }
    return request("/api/auth/me", { ...options, admin: true });
  },
};

export {
  API_BASE_URL,
  DEMO_AUTH_ENABLED,
  DEMO_TOKEN_PREFIX,
  SESSION_EXPIRED_EVENT,
  TOKEN_KEY,
};

/** Convert an API or frontend asset path to a usable browser URL. */
export function assetUrl(path) {
  if (!path || /^(https?:|data:|blob:)/i.test(path)) return path;
  if (path.startsWith("/images/")) return path;
  if (path.startsWith("/uploads/")) {
    if (!API_BASE_URL) return path;
    return `${apiOrigin()}${path}`;
  }
  return path;
}

export function productImageUrl(image) {
  return assetUrl(image);
}
