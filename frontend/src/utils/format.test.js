import { formatPrice, toLocalInputValue } from "./format";

describe("formatPrice", () => {
  it("formats whole rupees without decimals", () => {
    expect(formatPrice(2500)).toBe("₹2,500");
  });

  it("uses the Indian comma style for large amounts", () => {
    expect(formatPrice(250000)).toBe("₹2,50,000");
  });

  it("shows two decimals when there are paise", () => {
    expect(formatPrice(99.5)).toBe("₹99.50");
  });
});

describe("toLocalInputValue", () => {
  it("turns an ISO date into the format a datetime-local input needs", () => {
    const localDate = new Date(2026, 11, 20, 19, 5);
    expect(toLocalInputValue(localDate.toISOString())).toBe("2026-12-20T19:05");
  });
});