import { useMemo } from 'react'
import { useSubject } from '../observer/useSubject'
import { roleFromId } from './roles'
import { login, logout } from './session'
import { sessionStore } from './sessionStore'
import { decodeToken } from './tokenStorage'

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

export function useAuth() {
  const { token, endReason } = useSubject(sessionStore)
  const user = useMemo(() => userFromToken(token), [token])
  return { user, isAuthenticated: Boolean(token), sessionEndReason: endReason, login, logout }
}
