import { useState } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { Alert, Box, Button, Paper, TextField, Typography } from '@mui/material'
import { ApiCode, getErrorCode, getErrorMessage } from '../api/client'
import { SessionEndReason } from '../auth/sessionStore'
import { useAuth } from '../auth/useAuth'
import Logo from '../components/Logo'

const SESSION_END_MESSAGES = {
  [SessionEndReason.EXPIRED]: 'Your session expired. Please log in again.',
  [SessionEndReason.INVALID]: 'You were signed out. Please log in again.',
  [SessionEndReason.SUSPENDED]: 'Your account was suspended or removed. Contact an administrator.',
}

function loginErrorMessage(error) {
  switch (getErrorCode(error)) {
    case ApiCode.INVALID_CREDENTIALS:
      return 'Incorrect username or password.'
    case ApiCode.ACCOUNT_INACTIVE:
      return 'This account is inactive. Contact an administrator to reactivate it.'
    default:
      return getErrorMessage(error, 'Login failed')
  }
}

export default function LoginPage() {
  const { isAuthenticated, sessionEndReason, login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  // Where to go after logging in: the page that redirected here, or the main menu
  const destination = location.state?.from?.pathname ?? '/'

  if (isAuthenticated) {
    return <Navigate to={destination} replace />
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await login(username, password)
      navigate(destination, { replace: true })
    } catch (err) {
      setError(loginErrorMessage(err))
      setSubmitting(false)
    }
  }

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        p: 2,
      }}
    >
      <Paper elevation={3} sx={{ p: 4, width: '100%', maxWidth: 400 }}>
        <Typography variant="h4" component="h1" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          <Logo size={48} />
          Aperio
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          Sign in to continue
        </Typography>

        {error ? (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        ) : (
          sessionEndReason && (
            <Alert severity="info" sx={{ mb: 2 }}>
              {SESSION_END_MESSAGES[sessionEndReason]}
            </Alert>
          )
        )}

        <Box component="form" onSubmit={handleSubmit} >
          <TextField
            label="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            autoComplete="username"
            autoFocus
            required
            fullWidth
            margin="normal"
          />
          <TextField
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
            required
            fullWidth
            margin="normal"
          />
          <Button
            type="submit"
            variant="contained"
            size="large"
            fullWidth
            disabled={submitting}
            sx={{ mt: 2 }}
          >
            {submitting ? 'Signing in…' : 'Sign in'}
          </Button>
        </Box>
      </Paper>
    </Box>
  )
}
