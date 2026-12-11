
import { describe, expect, it, beforeEach } from "vitest";
import { getToken, setToken, removeToken } from "./token";

describe("token helpers", () => {
  beforeEach(() => {
    localStorage.clear();
  });

  it("stores and retrieves a token", () => {
    setToken("test-jwt-token");
    expect(getToken()).toBe("test-jwt-token");
  });

  it("returns null when no token exists", () => {
    expect(getToken()).toBeNull();
  });

  it("removes the stored token", () => {
    setToken("test-jwt-token");
    removeToken();
    expect(getToken()).toBeNull();
  });
});
