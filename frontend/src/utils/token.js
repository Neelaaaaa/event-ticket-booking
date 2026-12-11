export const TOKEN_KEY = "eventhub_token";

/** Reads the middle part of a JWT. Returns null if the token is missing or broken.
 *  (This only READS the token; the backend is still the one that verifies it.) */
export function decodeToken(token) {
  try {
    const part = token.split(".")[1];
    const base64 = part.replace(/-/g, "+").replace(/_/g, "/");
    const padded = base64 + "=".repeat((4 - (base64.length % 4)) % 4);
    const payload = JSON.parse(atob(padded));
    return {
      userId: Number(payload.sub),
      isAdmin: Boolean(payload.is_admin),
      expiresAt: payload.exp * 1000,
    };
  } catch {
    return null;
  }
}

export function isTokenValid(token, now = Date.now()) {
  const decoded = decodeToken(token);
  return decoded !== null && decoded.expiresAt > now;
}