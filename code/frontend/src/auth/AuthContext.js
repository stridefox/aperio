import { createContext, useContext } from 'react'

export const AuthContext = createContext(null)

/** Returns { user, isAuthenticated, login, logout }. Must be used inside <AuthProvider>. */
export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used inside <AuthProvider>')
  }
  return context
}
