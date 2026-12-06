const TOKEN_KEY = 'aperio.accessToken'

/**
 * Reads the claims from a JWT without verifying it.
 * The backend does the verifying; the frontend only needs the claims for display
 * and to tell whether the token has expired.
 */
export function decodeToken(token) {
  try {
    const payload = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(payload))
  } catch {
    return null
  }
}

/** True when the token's `exp` claim is in the past. */
export function isTokenExpired(token) {
  const exp = decodeToken(token)?.exp
  return typeof exp === 'number' && exp * 1000 <= Date.now()
}

/**
 * Returns the stored token, or null if there is none or it is unreadable.
 * An expired token is still returned: the backend can exchange it for a new one.
 */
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
