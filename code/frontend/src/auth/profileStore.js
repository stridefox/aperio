import Subject from '../observer/Subject'
import * as authApi from '../api/auth'
import { sessionStore } from './sessionStore'
import { decodeToken } from './tokenStorage'

const NO_PROFILE = { username: null, loading: false, failed: false, roleTitle: null, permissions: [] }

// Follows sessionStore and loads the role and permissions of whoever is logged in
class ProfileStore extends Subject {
  #state = NO_PROFILE
  #started = false

  getSnapshot = () => this.#state

  #update(changes) {
    this.#state = { ...this.#state, ...changes }
    this.notify(this.#state)
  }

  // Called once the session interceptor is installed, so /auth/me can renew an expired token
  start() {
    if (this.#started) return
    this.#started = true
    sessionStore.subscribe(() => this.#sync())
    this.#sync()
  }

  #sync() {
    const { token, restoring } = sessionStore.getSnapshot()
    if (restoring) return
    const username = token ? decodeToken(token)?.username ?? null : null
    if (username === this.#state.username) return
    if (!username) {
      this.#state = NO_PROFILE
      this.notify(this.#state)
      return
    }

    this.#update({ ...NO_PROFILE, username, loading: true })
    authApi
      .me()
      .then((profile) => {
        if (this.#state.username !== username) return
        this.#update({ loading: false, roleTitle: profile.role_title, permissions: profile.permissions })
      })
      .catch(() => {
        if (this.#state.username === username) this.#update({ loading: false, failed: true })
      })
  }
}

export const profileStore = new ProfileStore()
