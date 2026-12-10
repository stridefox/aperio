import Subject from '../observer/Subject'
import { TOKEN_KEY, clearToken, getStoredToken, isTokenExpired, storeToken } from './tokenStorage'

export const SessionEndReason = {
  EXPIRED: 'expired',
  INVALID: 'invalid',
  SUSPENDED: 'suspended',
}

// The single source of truth for the session. Only auth/session.js should change it.
class SessionStore extends Subject {
  #state

  constructor() {
    super()
    this.#state = SessionStore.#readState()
    window.addEventListener('storage', (event) => {
      // Another tab changed the token. (key is null when it cleared all of localStorage.)
      if (event.key === null || event.key === TOKEN_KEY) this.syncFromStorage()
    })
  }

  // A token that expired while the app was closed is renewed before the app is shown
  static #readState() {
    const token = getStoredToken()
    return { token, restoring: Boolean(token) && isTokenExpired(token), endReason: null }
  }

  getSnapshot = () => this.#state

  getToken() {
    return this.#state.token
  }

  #update(changes) {
    this.#state = { ...this.#state, ...changes }
    this.notify(this.#state)
  }

  start(token) {
    storeToken(token)
    this.#update({ token, restoring: false, endReason: null })
  }

  replaceToken(token) {
    storeToken(token)
    this.#update({ token })
  }

  // reason is null when the user chose to log out
  end(reason = null) {
    clearToken()
    this.#update({ token: null, restoring: false, endReason: reason })
  }

  finishRestoring() {
    if (this.#state.restoring) this.#update({ restoring: false })
  }

  syncFromStorage() {
    const next = SessionStore.#readState()
    if (next.token === this.#state.token && next.restoring === this.#state.restoring) return
    // Logged out in another tab: say why they're back at the login page
    const endReason = this.#state.token && !next.token ? SessionEndReason.INVALID : null
    this.#update({ ...next, endReason })
  }
}

export const sessionStore = new SessionStore()
