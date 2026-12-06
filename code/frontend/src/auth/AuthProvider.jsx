import { useCallback, useEffect, useMemo, useState } from 'react'
import { Box, CircularProgress } from '@mui/material'
import * as authApi from '../api/auth'
import client, { ApiCode, getErrorCode } from '../api/client'
import { AuthContext, SessionEndReason } from './AuthContext'
import { roleFromId } from './roles'
import {
  clearToken,
  decodeToken,
  getStoredToken,
  isTokenExpired,
  storeToken,
} from './tokenStorage'

// Requests whose 401s mean something other than "the session token was rejected"
const NO_RETRY_URLS = ['/auth/login', '/auth/refresh']

// Turns token claims into the user object the UI reads
function userFromToken(token) {
  if (!token) return null
  const claims = decodeToken(token)
  return {
    username: claims.username,
    userType: claims.user_type,
    roleId: claims.role_id,
    role: roleFromId(claims.role_id),
  }
}

function reasonFor(error) {
  return getErrorCode(error) === ApiCode.TOKEN_EXPIRED
    ? SessionEndReason.EXPIRED
    : SessionEndReason.INVALID
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(getStoredToken)
  const [sessionEndReason, setSessionEndReason] = useState(null)
  // A token that expired while the app was closed is renewed before anything renders
  const [restoring, setRestoring] = useState(() => {
    const stored = getStoredToken()
    return Boolean(stored) && isTokenExpired(stored)
  })

  const endSession = useCallback((reason = null) => {
    clearToken()
    setToken(null)
    setSessionEndReason(reason)
  }, [])

  // Swaps the expired token for a new one. Throws if the backend refuses.
  const renewToken = useCallback(async () => {
    const { access_token } = await authApi.refresh()
    storeToken(access_token)
    setToken(access_token)
  }, [])

  const login = useCallback(async (username, password) => {
    const { access_token } = await authApi.login(username, password)
    storeToken(access_token)
    setToken(access_token)
    setSessionEndReason(null)
  }, [])

  const logout = useCallback(async () => {
    try {
      await authApi.logout()
    } catch {
      // Clear the local session even if the backend call fails
    } finally {
      endSession()
    }
  }, [endSession])

  // Renew a token that expired while the app was closed
  useEffect(() => {
    if (!restoring) return

    async function restore() {
      try {
        await renewToken()
      } catch (error) {
        // With no response (backend down) keep the token; the next request retries
        if (error.response) endSession(reasonFor(error))
      } finally {
        setRestoring(false)
      }
    }
    restore()
  }, [restoring, renewToken, endSession])

  // When a request is rejected for its token: renew an expired token and retry once,
  // otherwise end the session. ProtectedRoute then sends the user to the login page.
  useEffect(() => {
    const interceptor = client.interceptors.response.use(undefined, async (error) => {
      const { config, response } = error
      const skip = NO_RETRY_URLS.some((url) => config?.url?.endsWith(url))
      if (response?.status !== 401 || !config || skip) {
        return Promise.reject(error)
      }

      if (!config.retried) {
        config.retried = true

        // Another request renewed the token after this one was sent: retry with the new one
        const current = getStoredToken()
        if (current && current !== config.sentToken) {
          return client(config)
        }

        if (getErrorCode(error) === ApiCode.TOKEN_EXPIRED) {
          try {
            await renewToken()
            return client(config)
          } catch (refreshError) {
            if (refreshError.response) endSession(reasonFor(refreshError))
            return Promise.reject(error)
          }
        }
      }

      endSession(reasonFor(error))
      return Promise.reject(error)
    })
    return () => client.interceptors.response.eject(interceptor)
  }, [renewToken, endSession])

  const value = useMemo(
    () => ({
      user: userFromToken(token),
      isAuthenticated: Boolean(token),
      sessionEndReason,
      login,
      logout,
    }),
    [token, sessionEndReason, login, logout],
  )

  if (restoring) {
    return (
      <Box sx={{ minHeight: '100vh', display: 'grid', placeItems: 'center' }}>
        <CircularProgress aria-label="Restoring session" />
      </Box>
    )
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
