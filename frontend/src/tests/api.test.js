/** @vitest-environment jsdom */
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";


async function loadApi(environment = {}) {
  vi.resetModules();
  vi.stubEnv("VITE_API_URL", environment.apiUrl ?? "http://localhost:8000");
  vi.stubEnv("VITE_DEMO_AUTH", environment.demoAuth ?? "false");
  if (environment.dev !== undefined) vi.stubEnv("DEV", environment.dev);
  return import("../api.js");
}

function response(status, body = null, headers = {}) {
  return new Response(body === null ? null : JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json", ...headers },
  });
}

afterEach(() => {
  window.sessionStorage.clear();
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
  vi.resetModules();
});

describe("api", () => {
  beforeEach(() => {
    vi.stubEnv("DEV", true);
  });

  it("defaults the base URL and sends JSON login credentials", async () => {
    const { api, API_BASE_URL } = await loadApi();
    expect(API_BASE_URL).toBe("http://localhost:8000");
    const fetchMock = vi.fn().mockResolvedValue(
      response(200, { ok: true, csrf_token: "csrf-value" }),
    );
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.login("admin@example.com", "secret")).resolves.toEqual({
      ok: true,
      csrf_token: "csrf-value",
    });
    expect(fetchMock.mock.calls[0][0]).toBe("http://localhost:8000/api/auth/login");
    expect(fetchMock.mock.calls[0][1].method).toBe("POST");
    expect(fetchMock.mock.calls[0][1].credentials).toBe("include");
    expect(fetchMock.mock.calls[0][1].headers.get("Content-Type")).toBe("application/json");
    expect(fetchMock.mock.calls[0][1].body).toBe(
      JSON.stringify({ email: "admin@example.com", password: "secret" }),
    );
  });

  it("uses relative same-origin paths when the API URL is empty", async () => {
    const { api, API_BASE_URL } = await loadApi({ apiUrl: "" });
    expect(API_BASE_URL).toBe("");
    const fetchMock = vi.fn().mockResolvedValue(response(200, []));
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.listProducts()).resolves.toEqual([]);
    expect(fetchMock.mock.calls[0][0]).toBe(`${window.location.origin}/api/products`);
  });

  it("uses the cookie and CSRF header on the configured API origin", async () => {
    const { api } = await loadApi({ apiUrl: "https://api.example.test///" });
    const fetchMock = vi.fn().mockResolvedValue(response(200, { email: "admin@example.com" }));
    vi.stubGlobal("fetch", fetchMock);

    await api.getMe();
    expect(fetchMock.mock.calls[0][0]).toBe("https://api.example.test/api/auth/me");
    expect(fetchMock.mock.calls[0][1].headers.get("Authorization")).toBeNull();
    expect(fetchMock.mock.calls[0][1].credentials).toBe("include");
  });

  it("restores the CSRF header from the authenticated session after a reload", async () => {
    const { api } = await loadApi();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(
      response(200, { ok: true, csrf_token: "initial-csrf" }),
    ));
    await api.login("admin@example.com", "secret");

    const reloadedApi = await loadApi();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(
      response(200, { email: "admin@example.com", csrf_token: "restored-csrf" }),
    ));
    await reloadedApi.api.currentAdmin();

    const fetchMock = vi.fn().mockResolvedValue(response(201, { id: "sample" }));
    vi.stubGlobal("fetch", fetchMock);
    await reloadedApi.api.createProduct({ id: "sample" });
    expect(fetchMock.mock.calls[0][1].headers.get("X-CSRF-Token")).toBe("restored-csrf");
  });

  it("uses backend authentication by default in development", async () => {
    const { api } = await loadApi({ demoAuth: "", dev: true });
    const fetchMock = vi.fn().mockResolvedValue(response(200, { ok: true, csrf_token: "csrf" }));
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.login("admin@example.com", "secret")).resolves.toMatchObject({ ok: true });
    expect(fetchMock).toHaveBeenCalledOnce();
    expect(fetchMock.mock.calls[0][0]).toBe("http://localhost:8000/api/auth/login");
  });

  it("uses cookie auth and CSRF headers for admin CRUD requests", async () => {
    const { api } = await loadApi();
    const loginMock = vi.fn().mockResolvedValue(response(200, { ok: true, csrf_token: "csrf-value" }));
    vi.stubGlobal("fetch", loginMock);
    await api.login("admin@example.com", "secret");
    const product = {
      id: "sample-product",
      name: "Sample Product",
      category: "bouquet",
      price: 2500,
      image: "/uploads/sample.jpg",
      description: "A sample product.",
      includes: null,
    };
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(response(201, product))
      .mockResolvedValueOnce(response(200, product))
      .mockResolvedValueOnce(response(204));
    vi.stubGlobal("fetch", fetchMock);

    await api.createProduct(product);
    await api.updateProduct(product.id, product);
    await api.deleteProduct(product.id);

    expect(fetchMock.mock.calls.map(([url, options]) => [url, options.method])).toEqual([
      ["http://localhost:8000/api/products", "POST"],
      ["http://localhost:8000/api/products/sample-product", "PUT"],
      ["http://localhost:8000/api/products/sample-product", "DELETE"],
    ]);
    for (const [, options] of fetchMock.mock.calls) {
      expect(options.headers.get("Authorization")).toBeNull();
      expect(options.headers.get("X-CSRF-Token")).toBe("csrf-value");
      expect(options.credentials).toBe("include");
    }
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual(product);
    expect(JSON.parse(fetchMock.mock.calls[1][1].body)).toEqual(product);
    expect(fetchMock.mock.calls[2][1].body).toBeUndefined();
  });

  it("submits reviews publicly and restricts listing and moderation to admin routes", async () => {
    const { api } = await loadApi();
    const review = { name: "Amina", rating: 5, comment: "Beautiful flowers, delivered on time." };
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(response(201, { id: 8, status: "pending" }))
      .mockResolvedValueOnce(response(200, [{ id: 8, name: "Amina", rating: 5, text: review.comment }]))
      .mockResolvedValueOnce(response(200, [{ id: 8, name: "Amina", rating: 5, text: review.comment, status: "pending" }]))
      .mockResolvedValueOnce(response(200, { id: 8, status: "approved" }));
    vi.stubGlobal("fetch", fetchMock);

    await api.submitReview(review);
    await api.listReviews();
    await api.adminReviews();
    await api.moderateReview(8, "approved");

    expect(fetchMock.mock.calls.map(([url, options]) => [url, options.method])).toEqual([
      ["http://localhost:8000/api/reviews", "POST"],
      ["http://localhost:8000/api/reviews", "GET"],
      ["http://localhost:8000/api/reviews/admin", "GET"],
      ["http://localhost:8000/api/reviews/8", "PATCH"],
    ]);
    expect(fetchMock.mock.calls[0][1].headers.get("Authorization")).toBeNull();
    expect(fetchMock.mock.calls[2][1].headers.get("Authorization")).toBeNull();
    expect(fetchMock.mock.calls[3][1].headers.get("Authorization")).toBeNull();
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual(review);
    expect(JSON.parse(fetchMock.mock.calls[3][1].body)).toEqual({ status: "approved" });
  });

  it("persists customer inquiries and orders and exposes protected admin updates", async () => {
    const { api } = await loadApi();
    const inquiry = { name: "Amina", phone: "0712345678", occasion: "Wedding" };
    const order = { name: "Amina", phone: "0712345678", delivery_area: "Westlands", items: [] };
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(response(201, { id: 3, status: "new" }))
      .mockResolvedValueOnce(response(200, [{ name: "Westlands", fee_kes: 800 }]))
      .mockResolvedValueOnce(response(201, { id: 4, public_ref: "OR-2026-000004" }))
      .mockResolvedValueOnce(response(200, [{ id: 3, status: "new" }]))
      .mockResolvedValueOnce(response(200, [{ id: 4, status: "new" }]))
      .mockResolvedValueOnce(response(200, { id: 3, status: "contacted" }))
      .mockResolvedValueOnce(response(200, { id: 4, status: "confirmed" }));
    vi.stubGlobal("fetch", fetchMock);

    await api.submitInquiry(inquiry);
    await api.deliveryAreas();
    await api.submitOrder(order);
    await api.adminInquiries();
    await api.adminOrders();
    await api.updateInquiryStatus(3, "contacted");
    await api.updateOrderStatus(4, "confirmed");

    expect(fetchMock.mock.calls.map(([url, options]) => [url, options.method])).toEqual([
      ["http://localhost:8000/api/inquiries", "POST"],
      ["http://localhost:8000/api/orders/delivery-areas", "GET"],
      ["http://localhost:8000/api/orders", "POST"],
      ["http://localhost:8000/api/inquiries/admin", "GET"],
      ["http://localhost:8000/api/orders/admin", "GET"],
      ["http://localhost:8000/api/inquiries/3", "PATCH"],
      ["http://localhost:8000/api/orders/4", "PATCH"],
    ]);
    for (const index of [3, 4, 5, 6]) {
      expect(fetchMock.mock.calls[index][1].headers.get("Authorization")).toBeNull();
    }
  });

  it("keeps demo mode opt-in and resolves a demo identity only in development", async () => {
    const { api } = await loadApi({ demoAuth: "true", dev: true });
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    await expect(api.login("Admin@orchid.co.ke", "demo")).resolves.toEqual({ ok: true, demo: true });
    await expect(api.getMe()).resolves.toEqual({ email: "preview-admin@orchid.local" });
    expect(fetchMock).not.toHaveBeenCalled();

    const productionApi = await loadApi({ demoAuth: "true", dev: false });
    const productionFetch = vi.fn().mockResolvedValue(response(401, { detail: "wrong login" }));
    vi.stubGlobal("fetch", productionFetch);
    await expect(productionApi.api.login("admin@example.com", "demo")).rejects.toMatchObject({
      status: 401,
    });
    expect(productionFetch).toHaveBeenCalledTimes(1);
  });

  it("retries a failed GET once but does not retry writes", async () => {
    const { api } = await loadApi();
    const fetchMock = vi.fn()
      .mockRejectedValueOnce(new TypeError("offline"))
      .mockResolvedValueOnce(response(200, []));
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.listProducts()).resolves.toEqual([]);
    expect(fetchMock).toHaveBeenCalledTimes(2);

    fetchMock.mockRejectedValue(new TypeError("offline"));
    await expect(api.createProduct({})).rejects.toMatchObject({ code: "network_error" });
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });

  it("aborts a request after the timeout and returns a network ApiError", async () => {
    const { api } = await loadApi();
    vi.spyOn(window, "setTimeout").mockImplementation((callback) => {
      callback();
      return 1;
    });
    const fetchMock = vi.fn((_url, options) => new Promise((_resolve, reject) => {
      if (options.signal.aborted) {
        reject(new DOMException("Aborted", "AbortError"));
      } else {
        options.signal.addEventListener("abort", () => reject(new DOMException("Aborted", "AbortError")));
      }
    }));
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.listProducts()).rejects.toMatchObject({
      status: 0,
      code: "network_error",
      message: expect.stringMatching(/cannot reach the server/i),
    });
  });

  it("handles 204, empty bodies, and invalid successful JSON", async () => {
    const { api } = await loadApi();
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(response(204))
      .mockResolvedValueOnce(new Response("", { status: 200 }))
      .mockResolvedValueOnce(new Response("not-json", { status: 200 })));

    await expect(api.deleteProduct("a-product")).resolves.toBeNull();
    await expect(api.health()).resolves.toBeNull();
    await expect(api.health()).rejects.toMatchObject({ code: "invalid_json", status: 200 });
  });

  it.each([
    [400, "The request could not be processed."],
    [401, "Incorrect email or password"],
    [404, "The requested resource was not found."],
    [409, "That id already exists."],
    [413, "The image is too large. The maximum size is 5 MB."],
    [415, "Unsupported image type. Use JPEG, PNG, WebP, or GIF."],
    [422, "Please fix the highlighted fields."],
    [429, "Too many attempts. Please wait 7 seconds and try again."],
  ])("maps HTTP %i to a friendly ApiError", async (status, message) => {
    const { api } = await loadApi();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(
      response(status, {
        detail: status === 400
          ? "The request could not be processed."
          : status === 404
            ? "The requested resource was not found."
            : "backend detail",
      }, status === 429 ? { "Retry-After": "7" } : {}),
    ));

    await expect(api.login("admin@example.com", "wrong")).rejects.toMatchObject({
      status,
      message,
      retryAfter: status === 429 ? 7 : null,
    });
  });

  it("accepts both error shapes and extracts backend field errors", async () => {
    const { api } = await loadApi();
    vi.stubGlobal("fetch", vi.fn()
      .mockResolvedValueOnce(response(422, {
        error: { code: "validation_error", message: "Invalid product", details: [{ field: "price", message: "Must be an integer." }] },
      }))
      .mockResolvedValueOnce(response(404, { message: "Not found in alternate API" })));

    await expect(api.createProduct({})).rejects.toMatchObject({
      code: "validation_error",
      fieldErrors: [{ field: "price", message: "Must be an integer." }],
    });
    await expect(api.health()).rejects.toMatchObject({ message: "Not found in alternate API" });
  });

  it("dispatches expiry on admin 401", async () => {
    const { api, SESSION_EXPIRED_EVENT } = await loadApi();
    const listener = vi.fn();
    window.addEventListener(SESSION_EXPIRED_EVENT, listener);
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response(401, { detail: "expired" })));

    await expect(api.getMe()).rejects.toMatchObject({ status: 401 });
    expect(listener).toHaveBeenCalledTimes(1);
    window.removeEventListener(SESSION_EXPIRED_EVENT, listener);
  });

  it("maps an authenticated 401 to the session-expired message", async () => {
    const { api } = await loadApi();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response(401, { detail: "expired" })));
    await expect(api.getMe()).rejects.toMatchObject({
      message: "Session expired. Please sign in again.",
    });
  });

  it("does not set multipart Content-Type and builds asset URLs correctly", async () => {
    const { api, assetUrl } = await loadApi({ apiUrl: "https://api.example.test/" });
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(response(200, { provider: "local" }))
      .mockResolvedValueOnce(response(201, { image: "/uploads/photo.jpg" }));
    vi.stubGlobal("fetch", fetchMock);
    await api.uploadProductImage(new File(["image"], "photo.jpg", { type: "image/jpeg" }));
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(fetchMock.mock.calls[1][1].headers.has("Content-Type")).toBe(false);
    expect(fetchMock.mock.calls[1][1].headers.get("Authorization")).toBeNull();
    expect(fetchMock.mock.calls[1][1].body.has("image")).toBe(true);
    expect(fetchMock.mock.calls[1][1].body.get("image")).toBeInstanceOf(File);

    expect(assetUrl("https://cdn.example.test/image.jpg")).toBe("https://cdn.example.test/image.jpg");
    expect(assetUrl("/images/bouquets/rose.jpg")).toBe("/images/bouquets/rose.jpg");
    expect(assetUrl("/other/static/path")).toBe("/other/static/path");
    expect(assetUrl("/uploads/photo.jpg")).toBe("https://api.example.test/uploads/photo.jpg");
    const sameOriginApi = await loadApi({ apiUrl: "" });
    expect(sameOriginApi.assetUrl("/uploads/photo.jpg")).toBe("/uploads/photo.jpg");
  });

  it("uploads directly to S3 and finalizes through the authenticated API", async () => {
    const { api } = await loadApi({ apiUrl: "https://api.example.test" });
    const fetchMock = vi.fn()
      .mockResolvedValueOnce(response(200, { provider: "s3" }))
      .mockResolvedValueOnce(response(201, {
        uploadId: "upload-123",
        uploadUrl: "https://upload.example.test/",
        fields: { key: "staging/upload-123", "Content-Type": "image/jpeg" },
      }))
      .mockResolvedValueOnce(new Response(null, { status: 204 }))
      .mockResolvedValueOnce(response(200, { image: "https://cdn.example.test/products/photo.jpg" }));
    vi.stubGlobal("fetch", fetchMock);

    await expect(api.uploadProductImage(new File(["image"], "photo.jpg", { type: "image/jpeg" })))
      .resolves.toEqual({ image: "https://cdn.example.test/products/photo.jpg" });

    expect(fetchMock.mock.calls[2][0]).toBe("https://upload.example.test/");
    expect(fetchMock.mock.calls[2][1].credentials).toBe("omit");
    expect(fetchMock.mock.calls[2][1].body.get("key")).toBe("staging/upload-123");
    expect(fetchMock.mock.calls[2][1].body.get("file")).toBeInstanceOf(File);
    expect(fetchMock.mock.calls[3][0]).toBe("https://api.example.test/api/products/images/upload-123/complete");
    expect(fetchMock.mock.calls[3][1].credentials).toBe("include");
  });

  it("normalizes network errors", async () => {
    const { api } = await loadApi();
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    await expect(api.listProducts()).rejects.toMatchObject({
      status: 0,
      code: "network_error",
      message: expect.stringMatching(/cannot reach the server/i),
    });
  });
});
