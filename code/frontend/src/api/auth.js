import client from './client'

// The backend uses OAuth2PasswordRequestForm, so credentials are form-encoded
export async function login(username, password) {
  const form = new URLSearchParams({ username, password })
  const response = await client.post('/auth/login', form)
  return response.data.api_data.data
}

export async function logout() {
  await client.post('/auth/logout')
}

let pendingRefresh = null

// The backend invalidates the old token on refresh, so concurrent callers must
// share one request: a second refresh with the same token would be rejected.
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

// The logged-in user's role and the names of the permissions it grants
export async function me() {
  const response = await client.get('/auth/me')
  return response.data.api_data.data
}
