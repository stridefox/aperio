import axios from 'axios'
import { getStoredToken } from '../auth/tokenStorage'

// All requests go to /api, which the Vite dev server proxies to the FastAPI backend
const client = axios.create({ baseURL: '/api' })

// Attach the access token (if any) to every request
client.interceptors.request.use((config) => {
  const token = getStoredToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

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
