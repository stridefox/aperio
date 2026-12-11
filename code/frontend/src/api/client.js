import axios from 'axios'
import { sessionStore } from '../auth/sessionStore'

// api_status_code values the backend uses for auth failures
export const ApiCode = {
  INVALID_CREDENTIALS: 40100, // also "not authenticated" when no token was sent
  INVALID_TOKEN: 40101, // bad signature, malformed, or logged out
  TOKEN_EXPIRED: 40102,
  ACCOUNT_INACTIVE: 40300,
}

// All requests go to /api, which the Vite dev server proxies to the FastAPI backend
const client = axios.create({ baseURL: '/api' })

client.interceptors.request.use((config) => {
  const token = sessionStore.getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  // So a 401 can tell whether the token has been renewed since this request was sent
  config.sentToken = token
  return config
})

export function getErrorCode(error) {
  return error.response?.data?.api_data?.api_status_code ?? null
}

// Backend errors follow ResponseModel: { api_data: { api_status_message } }
export function getErrorMessage(error, fallback = 'Something went wrong') {
  if (!error.response) {
    return 'Could not reach the server. Is the backend running?'
  }
  const data = error.response.data
  // Request validation errors (422) use FastAPI's own shape: detail is a list of { msg }
  if (Array.isArray(data?.detail)) {
    return data.detail.map((item) => String(item.msg).replace(/^Value error, /, '')).join(' ') || fallback
  }
  return data?.api_data?.api_status_message ?? fallback
}

export default client
