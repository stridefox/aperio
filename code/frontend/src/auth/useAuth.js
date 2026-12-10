import { useMemo } from 'react'
import { useSubject } from '../observer/useSubject'
import { profileStore } from './profileStore'
import { login, logout } from './session'
import { sessionStore } from './sessionStore'
import { decodeToken } from './tokenStorage'

export function useAuth() {
  const { token, endReason } = useSubject(sessionStore)
  const profile = useSubject(profileStore)
  const user = useMemo(() => {
    if (!token) return null
    const claims = decodeToken(token)
    return {
      username: claims.username,
      userType: claims.user_type,
      roleId: claims.role_id,
      roleTitle: profile.roleTitle,
      permissions: profile.permissions,
      permissionsFailed: profile.failed,
    }
  }, [token, profile])
  return { user, isAuthenticated: Boolean(token), sessionEndReason: endReason, login, logout }
}
