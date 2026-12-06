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

function isExpired(claims) {
  return typeof claims.exp === 'number' && claims.exp * 1000 <= Date.now()
}

/** Returns the stored token, or null if there is none or it is unreadable or expired. */
export function getStoredToken() {
  const token = localStorage.getItem(TOKEN_KEY)
  if (!token) return null

  const claims = decodeToken(token)
  if (!claims || isExpired(claims)) {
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
