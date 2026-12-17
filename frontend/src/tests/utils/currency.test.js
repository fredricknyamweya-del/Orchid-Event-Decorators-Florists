import { describe, expect, it } from "vitest";
import { formatCurrency } from "../../utils/currency.js";

describe("formatCurrency", () => {
  it.each([
    [0, "KSh 0"],
    [1500, "KSh 1,500"],
    [4500, "KSh 4,500"],
    [1000000, "KSh 1,000,000"],
  ])("should format %s as %s", (amount, expected) => {
    expect(formatCurrency(amount)).toBe(expected);
  });

  it("should preserve a negative sign", () => {
    expect(formatCurrency(-1500)).toBe("KSh -1,500");
  });

  it("should format fractional amounts with up to two decimal places", () => {
    expect(formatCurrency(1500.5)).toBe("KSh 1,500.5");
    expect(formatCurrency(1500.567)).toBe("KSh 1,500.57");
  });

  it("should coerce null and numeric strings to numbers", () => {
    expect(formatCurrency(null)).toBe("KSh 0");
    expect(formatCurrency("4500")).toBe("KSh 4,500");
  });

  it.each([Number.NaN, Number.POSITIVE_INFINITY, "not a number"]) (
    "should reject a non-finite value such as %s",
    (amount) => {
      expect(() => formatCurrency(amount)).toThrow(
        "Currency amount must be a finite number.",
      );
    },
  );
});