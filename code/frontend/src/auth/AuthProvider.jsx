import { useEffect } from 'react'
import { Box, CircularProgress } from '@mui/material'
import { useSubject } from '../observer/useSubject'
import { profileStore } from './profileStore'
import { installSessionInterceptor, restoreSession } from './session'
import { sessionStore } from './sessionStore'

export function AuthProvider({ children }) {
  const { restoring, token } = useSubject(sessionStore)
  const profile = useSubject(profileStore)

  useEffect(() => {
    const uninstall = installSessionInterceptor()
    profileStore.start()
    return uninstall
  }, [])
  useEffect(() => {
    restoreSession()
  }, [])

  // Pages and menus depend on the user's permissions, so wait for them too
  if (restoring || (token && (profile.loading || !profile.username))) {
    return (
      <Box sx={{ minHeight: '100vh', display: 'grid', placeItems: 'center' }}>
        <CircularProgress aria-label="Restoring session" />
      </Box>
    )
  }
  return children
}
