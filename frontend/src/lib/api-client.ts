import axios from 'axios'

/**
 * Single Axios instance for the whole app. Every feature module imports
 * *this*, rather than constructing its own client — that's what makes it
 * possible to attach one auth-refresh interceptor (Milestone 2) that every
 * request benefits from automatically.
 */
export const apiClient = axios.create({
  // In dev, Vite's proxy (see vite.config.ts) forwards `/api/*` to the
  // backend, so relative URLs work identically in dev and in the production
  // NGINX setup (see ../../nginx/nginx.conf) — no environment-specific base
  // URL branching needed.
  baseURL: import.meta.env.VITE_API_URL ?? '/api/v1',
  timeout: 15_000,
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Centralized place to normalize error shapes (our backend returns
    // `{ error: { code, message } }` — see app/core/exceptions.py) and, from
    // Milestone 2 on, to trigger a token refresh on 401s.
    return Promise.reject(error)
  },
)
