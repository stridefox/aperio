import { useCallback, useEffect, useMemo, useState } from 'react'
import * as authApi from '../api/auth'
import client from '../api/client'
import { AuthContext } from './AuthContext'
import { clearToken, decodeToken, getStoredToken, storeToken } from './tokenStorage'

// Turns token claims into the user object the UI reads
function userFromToken(token) {
  if (!token) return null
  const claims = decodeToken(token)
  return {
    username: claims.username,
    userType: claims.user_type,
    roleId: claims.role_id,
  }
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(getStoredToken)

  const clearSession = useCallback(() => {
    clearToken()
    setToken(null)
  }, [])

  const login = useCallback(async (username, password) => {
    const { access_token } = await authApi.login(username, password)
    storeToken(access_token)
    setToken(access_token)
  }, [])

  const logout = useCallback(async () => {
    try {
      await authApi.logout()
    } catch {
      // Clear the local session even if the backend call fails
    } finally {
      clearSession()
    }
  }, [clearSession])

  // If any request comes back 401 (expired or invalidated token), drop the session.
  // ProtectedRoute then sends the user back to the login page.
  useEffect(() => {
    const interceptor = client.interceptors.response.use(undefined, (error) => {
      const isLoginRequest = error.config?.url?.endsWith('/auth/login')
      if (error.response?.status === 401 && !isLoginRequest) {
        clearSession()
      }
      return Promise.reject(error)
    })
    return () => client.interceptors.response.eject(interceptor)
  }, [clearSession])

  const value = useMemo(
    () => ({
      user: userFromToken(token),
      isAuthenticated: Boolean(token),
      login,
      logout,
    }),
    [token, login, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
