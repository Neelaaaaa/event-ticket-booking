import { decodeToken, isTokenValid } from "./token";

// Builds a fake token in the same format the backend uses
function makeToken(payload) {
  const encoded = btoa(JSON.stringify(payload))
    .replace(/=+$/, "")
    .replace(/\+/g, "-")
    .replace(/\//g, "_");
  return `header.${encoded}.signature`;
}

const inOneHour = Math.floor(Date.now() / 1000) + 3600;
const oneHourAgo = Math.floor(Date.now() / 1000) - 3600;

describe("decodeToken", () => {
  it("reads the user id, admin flag and expiry", () => {
    const token = makeToken({ sub: "7", is_admin: true, exp: inOneHour });
    expect(decodeToken(token)).toEqual({ userId: 7, isAdmin: true, expiresAt: inOneHour * 1000 });
  });

  it("returns null for a broken token", () => {
    expect(decodeToken("not-a-token")).toBeNull();
    expect(decodeToken(null)).toBeNull();
  });
});

describe("isTokenValid", () => {
  it("is true for a token that has not expired", () => {
    expect(isTokenValid(makeToken({ sub: "1", is_admin: false, exp: inOneHour }))).toBe(true);
  });

  it("is false for an expired token", () => {
    expect(isTokenValid(makeToken({ sub: "1", is_admin: false, exp: oneHourAgo }))).toBe(false);
  });

  it("is false when there is no token", () => {
    expect(isTokenValid(null)).toBe(false);
  });
});