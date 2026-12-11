
import { getErrorMessage } from "./errors";

describe("getErrorMessage", () => {
  it("returns the backend's text detail", () => {
    const error = { response: { data: { detail: "Not enough seats available" } } };
    expect(getErrorMessage(error)).toBe("Not enough seats available");
  });

  it("returns the first message from a validation error list", () => {
    const error = {
      response: { data: { detail: [{ msg: "Input should be greater than or equal to 1" }] } },
    };
    expect(getErrorMessage(error)).toBe("Input should be greater than or equal to 1");
  });

  it("explains when the server cannot be reached", () => {
    const error = { request: {} };
    expect(getErrorMessage(error)).toBe("Cannot reach the server. Is the backend running?");
  });

  it("falls back to a generic message", () => {
    expect(getErrorMessage({})).toBe("Something went wrong. Please try again.");
  });
});
