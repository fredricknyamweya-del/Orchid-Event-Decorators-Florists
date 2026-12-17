import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { getSameDayCutoffMessage } from "../../utils/delivery.js";

const sameDayMessage = "Order before 12 noon Nairobi time for same-day delivery.";
const cutoffPassedMessage =
  "Today's same-day cut-off has passed. Contact us to confirm delivery timing.";

beforeEach(() => {
  vi.useFakeTimers();
});

afterEach(() => {
  vi.useRealTimers();
});

describe("getSameDayCutoffMessage", () => {
  it("should allow same-day delivery at 11:59:59 Nairobi time", () => {
    vi.setSystemTime(new Date("2026-12-16T08:59:59.000Z"));

    expect(getSameDayCutoffMessage()).toBe(sameDayMessage);
  });

  it("should report the cut-off passed at 12:00:00 Nairobi time", () => {
    vi.setSystemTime(new Date("2026-12-16T09:00:00.000Z"));

    expect(getSameDayCutoffMessage()).toBe(cutoffPassedMessage);
  });

  it("should use Nairobi time across the UTC midnight boundary", () => {
    vi.setSystemTime(new Date("2026-12-15T21:00:00.000Z"));

    expect(getSameDayCutoffMessage()).toBe(sameDayMessage);
  });

  it("should report the cut-off passed immediately before Nairobi midnight", () => {
    vi.setSystemTime(new Date("2026-12-15T20:59:59.000Z"));

    expect(getSameDayCutoffMessage()).toBe(cutoffPassedMessage);
  });

  it("should return the after-cutoff wording at the Nairobi end of day", () => {
    vi.setSystemTime(new Date("2026-12-16T20:59:59.000Z"));

    expect(getSameDayCutoffMessage()).toBe(cutoffPassedMessage);
  });

  it("should throw when the Nairobi hour cannot be determined", () => {
    vi.spyOn(Intl, "DateTimeFormat").mockImplementation(() => ({
      formatToParts: () => [],
    }));

    expect(() => getSameDayCutoffMessage()).toThrow(
      "Unable to determine the current Africa/Nairobi time.",
    );
  });
});