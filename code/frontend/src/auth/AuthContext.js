import { createContext, useContext } from 'react'

export const AuthContext = createContext(null)

/** Why the user was logged out without asking to be. */
export const SessionEndReason = {
  EXPIRED: 'expired',
  INVALID: 'invalid',
}

/**
 * Returns { user, isAuthenticated, sessionEndReason, login, logout }.
 * Must be used inside <AuthProvider>.
 */
export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used inside <AuthProvider>')
  }
  return context
}
