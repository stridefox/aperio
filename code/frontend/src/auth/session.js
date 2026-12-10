import * as authApi from '../api/auth'
import client, { ApiCode, getErrorCode } from '../api/client'
import { SessionEndReason, sessionStore } from './sessionStore'

// A 401 from these means bad credentials or an unusable token, not "retry me"
const NO_RETRY_URLS = ['/auth/login', '/auth/refresh']

function reasonFor(error) {
  switch (getErrorCode(error)) {
    case ApiCode.TOKEN_EXPIRED:
      return SessionEndReason.EXPIRED
    case ApiCode.ACCOUNT_SUSPENDED:
      return SessionEndReason.SUSPENDED
    default:
      return SessionEndReason.INVALID
  }
}

export async function login(username, password) {
  const { access_token } = await authApi.login(username, password)
  sessionStore.start(access_token)
}

export async function logout() {
  try {
    await authApi.logout()
  } catch {
    // End the local session even if the backend call fails
  } finally {
    sessionStore.end()
  }
}

async function renewToken() {
  const { access_token } = await authApi.refresh()
  sessionStore.replaceToken(access_token)
}

export async function restoreSession() {
  if (!sessionStore.getSnapshot().restoring) return
  try {
    await renewToken()
  } catch (error) {
    // With no response (backend down) keep the token; the next request retries
    if (error.response) sessionStore.end(reasonFor(error))
  } finally {
    sessionStore.finishRestoring()
  }
}

// On a 401: renew an expired token and retry once; otherwise end the session
export function installSessionInterceptor() {
  const id = client.interceptors.response.use(undefined, async (error) => {
    const { config, response } = error
    const skip = NO_RETRY_URLS.some((url) => config?.url?.endsWith(url))
    if (response?.status !== 401 || !config || skip) {
      return Promise.reject(error)
    }

    if (!config.retried) {
      config.retried = true

      // The token was renewed (here or in another tab) after this request was sent
      const current = sessionStore.getToken()
      if (current && current !== config.sentToken) {
        return client(config)
      }

      if (getErrorCode(error) === ApiCode.TOKEN_EXPIRED) {
        try {
          await renewToken()
          return client(config)
        } catch (refreshError) {
          if (refreshError.response) sessionStore.end(reasonFor(refreshError))
          return Promise.reject(error)
        }
      }
    }

    sessionStore.end(reasonFor(error))
    return Promise.reject(error)
  })
  return () => client.interceptors.response.eject(id)
}
