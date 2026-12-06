import axios from 'axios'
import { getStoredToken } from '../auth/tokenStorage'

/** api_status_code values the backend uses for auth failures. */
export const ApiCode = {
  INVALID_CREDENTIALS: 40100, // also "not authenticated" when no token was sent
  INVALID_TOKEN: 40101, // bad signature, malformed, or logged out
  TOKEN_EXPIRED: 40102,
  ACCOUNT_INACTIVE: 40300,
}

// All requests go to /api, which the Vite dev server proxies to the FastAPI backend
const client = axios.create({ baseURL: '/api' })

// Attach the access token (if any) to every request
client.interceptors.request.use((config) => {
  const token = getStoredToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  // Remember which token this request used, so a 401 can be compared with the current one
  config.sentToken = token
  return config
})

/** Returns the backend's api_status_code from a failed request, or null if there is none. */
export function getErrorCode(error) {
  return error.response?.data?.api_data?.api_status_code ?? null
}

/**
 * Pulls a readable message out of a failed request.
 * Backend errors follow ResponseModel: { api_data: { api_status_message } }.
 */
export function getErrorMessage(error, fallback = 'Something went wrong') {
  if (!error.response) {
    return 'Could not reach the server. Is the backend running?'
  }
  return error.response.data?.api_data?.api_status_message ?? fallback
}

export default client
