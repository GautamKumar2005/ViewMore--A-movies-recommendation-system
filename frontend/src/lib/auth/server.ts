import { createNeonAuth } from "@neondatabase/auth/next/server";

const baseUrl = process.env.NEON_AUTH_BASE_URL || "https://example.neon.tech/neondb/auth";
const cookieSecret =
  process.env.NEON_AUTH_COOKIE_SECRET || "viewmore-dev-cookie-secret-minimum-32-chars";

export const neonAuth = createNeonAuth({
  baseUrl,
  cookies: {
    secret: cookieSecret,
  },
});
