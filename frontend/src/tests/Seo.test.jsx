/** @vitest-environment jsdom */
import { describe, expect, it } from "vitest";
import { render } from "@testing-library/react";
import Seo from "../components/Seo.jsx";
import { businessJsonLd, productJsonLd } from "../seo/jsonld.js";

function getMeta(selector) {
  return document.head.querySelector(selector)?.getAttribute("content");
}

describe("Seo", () => {
  it("renders title, description, canonical, and Open Graph tags", () => {
    render(
      <Seo
        title="Test flowers in Nairobi"
        description="Test bouquet description"
        path="/flowers/test-rose"
        type="product"
      />,
    );

    expect(document.querySelector("title")?.textContent).toBe("Test flowers in Nairobi");
    expect(getMeta('meta[name="description"]')).toBe("Test bouquet description");
    expect(document.head.querySelector('link[rel="canonical"]')?.getAttribute("href")).toBe(
      "http://localhost:5173/flowers/test-rose",
    );
    expect(getMeta('meta[property="og:title"]')).toBe("Test flowers in Nairobi");
    expect(getMeta('meta[property="og:image:width"]')).toBe("1200");
    expect(getMeta('meta[property="og:image:height"]')).toBe("630");
  });

  it("renders noindex only when requested", () => {
    const { rerender } = render(<Seo title="Indexable" />);
    expect(document.head.querySelector('meta[name="robots"]')).toBeNull();

    rerender(<Seo title="Admin" noindex />);
    expect(document.head.querySelector('meta[name="robots"]')?.getAttribute("content")).toBe(
      "noindex,nofollow",
    );
  });

  it("renders valid JSON-LD without review or rating fields", () => {
    const value = businessJsonLd();
    const { container } = render(<Seo jsonLd={value} />);
    const script = container.querySelector('script[type="application/ld+json"]');
    const parsed = JSON.parse(script.textContent);

    expect(parsed["@type"]).toBe("Florist");
    expect(JSON.stringify(parsed)).not.toMatch(/aggregateRating|review|rating/i);
  });

  it("creates product offers with numeric KES prices", () => {
    const value = productJsonLd(
      { id: "rose", name: "Rose", description: "A rose", price: 4500 },
      "http://localhost:5173/flowers/rose",
      "http://localhost:5173/og-default.jpg",
    );

    expect(value.offers.priceCurrency).toBe("KES");
    expect(value.offers.price).toBe(4500);
    expect(typeof value.offers.price).toBe("number");
    expect(JSON.stringify(value)).not.toMatch(/aggregateRating|review|rating/i);
  });
});
