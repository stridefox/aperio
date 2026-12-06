// Only sessionStore.js should save or clear the token, so its observers see every change.
export const TOKEN_KEY = 'aperio.accessToken'

// Not verified: that's the backend's job. The claims are only for display and expiry.
export function decodeToken(token) {
  try {
    const payload = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(payload))
  } catch {
    return null
  }
}

export function isTokenExpired(token) {
  const exp = decodeToken(token)?.exp
  return typeof exp === 'number' && exp * 1000 <= Date.now()
}

// An expired token is still returned: the backend can exchange it for a new one
export function getStoredToken() {
  const token = localStorage.getItem(TOKEN_KEY)
  if (!token) return null

  if (!decodeToken(token)) {
    localStorage.removeItem(TOKEN_KEY)
    return null
  }
  return token
}

export function storeToken(token) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken() {
  localStorage.removeItem(TOKEN_KEY)
}
