import { useEffect } from 'react'
import { Box, CircularProgress } from '@mui/material'
import { useSubject } from '../observer/useSubject'
import { installSessionInterceptor, restoreSession } from './session'
import { sessionStore } from './sessionStore'

export function AuthProvider({ children }) {
  const { restoring } = useSubject(sessionStore)

  useEffect(() => installSessionInterceptor(), [])
  useEffect(() => {
    restoreSession()
  }, [])

  if (restoring) {
    return (
      <Box sx={{ minHeight: '100vh', display: 'grid', placeItems: 'center' }}>
        <CircularProgress aria-label="Restoring session" />
      </Box>
    )
  }
  return children
}
