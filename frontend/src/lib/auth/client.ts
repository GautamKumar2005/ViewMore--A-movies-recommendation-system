"use client";

import { createAuthClient } from "@neondatabase/auth";

const authBaseUrl =
  process.env.NEXT_PUBLIC_NEON_AUTH_BASE_URL ||
  (typeof window !== "undefined"
    ? `${window.location.origin}/api/auth`
    : "http://localhost:3000/api/auth");

export const neonAuthClient = createAuthClient(authBaseUrl);
