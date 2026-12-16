import { vi } from "vitest";

export function mockFetch({ status = 200, body = {}, headers = {} } = {}) {
  const responseHeaders = new Headers(headers);
  const hasBody = ![204, 205, 304].includes(status) && body !== null;
  let responseBody = null;

  if (hasBody) {
    if (typeof body === "string") {
      responseBody = body;
    } else {
      responseBody = JSON.stringify(body);
      if (!responseHeaders.has("content-type")) {
        responseHeaders.set("content-type", "application/json");
      }
    }
  }

  const fetchMock = vi.fn().mockResolvedValue(
    new Response(responseBody, {
      status,
      headers: responseHeaders,
    }),
  );

  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}