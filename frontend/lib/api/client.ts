import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
});

// Set by <AuthBridge /> so every request carries the Clerk session token.
let getToken: (() => Promise<string | null>) | null = null;
let markReady: () => void = () => {};
const ready = new Promise<void>((resolve) => {
  markReady = resolve;
});

export function setTokenGetter(fn: (() => Promise<string | null>) | null) {
  getToken = fn;
  if (fn) markReady(); // Clerk has loaded; requests may now proceed with a token
}

api.interceptors.request.use(async (config) => {
  // Wait (max 8 s) for Clerk to load so the first request after a page load is authenticated.
  await Promise.race([ready, new Promise((r) => setTimeout(r, 8000))]);
  const token = await getToken?.();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export function errorMessage(err: unknown, fallback: string): string {
  const detail = (err as { response?: { data?: { detail?: unknown } } })?.response?.data?.detail;
  return typeof detail === "string" ? detail : fallback;
}

export default api;
