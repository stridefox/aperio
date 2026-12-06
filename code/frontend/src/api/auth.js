import client from './client'

/**
 * Logs in with a username and password.
 * The backend uses OAuth2PasswordRequestForm, so credentials are sent form-encoded.
 * Returns { token_type, access_token }.
 */
export async function login(username, password) {
  const form = new URLSearchParams({ username, password })
  const response = await client.post('/auth/login', form)
  return response.data.api_data.data
}

/** Invalidates the current access token on the backend. */
export async function logout() {
  await client.post('/auth/logout')
}

let pendingRefresh = null

/**
 * Exchanges the current (expired) token for a new one. Returns { token_type, access_token }.
 * The backend invalidates the old token, so concurrent callers share one request
 * instead of each trying to refresh a token the first call already used up.
 */
export function refresh() {
  if (!pendingRefresh) {
    pendingRefresh = client
      .post('/auth/refresh')
      .then((response) => response.data.api_data.data)
      .finally(() => {
        pendingRefresh = null
      })
  }
  return pendingRefresh
}
