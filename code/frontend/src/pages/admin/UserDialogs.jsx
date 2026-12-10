import { useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  MenuItem,
  TextField,
} from '@mui/material'
import { getErrorMessage } from '../../api/client'
import { ROLE_LABELS, roleFromId } from '../../auth/roles'

const ROLE_IDS = [1, 2, 3]
const USER_TYPES = ['Human', 'AI Agent']

// Runs an action from a dialog, keeping the dialog open with the error if it fails
function useSubmit(action, onDone) {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event?.preventDefault()
    setSubmitting(true)
    setError('')
    try {
      onDone(await action())
    } catch (err) {
      setError(getErrorMessage(err))
      setSubmitting(false)
    }
  }

  return { submitting, error, submit }
}

const EMPTY_USER = {
  username: '',
  password: '',
  email: '',
  first_name: '',
  last_name: '',
  user_type: 'Human',
  role_id: 3,
  supervisor_id: '',
}

export function AddUserDialog({ onCreate, onClose, onDone }) {
  const [form, setForm] = useState(EMPTY_USER)
  const { submitting, error, submit } = useSubmit(
    () => onCreate({ ...form, supervisor_id: form.supervisor_id === '' ? null : Number(form.supervisor_id) }),
    onDone,
  )
  const field = (name) => ({
    value: form[name],
    onChange: (event) => setForm({ ...form, [name]: event.target.value }),
    fullWidth: true,
    margin: 'dense',
  })

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <Box component="form" onSubmit={submit}>
        <DialogTitle>Add user</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, columnGap: 2 }}>
            <TextField label="First name" required autoFocus {...field('first_name')} />
            <TextField label="Last name" required {...field('last_name')} />
            <TextField label="Username" required {...field('username')} />
            <TextField label="Email" type="email" required {...field('email')} />
            <TextField label="Password" type="password" required autoComplete="new-password" {...field('password')} />
            <TextField label="Supervisor ID" type="number" {...field('supervisor_id')} />
            <TextField label="Role" select {...field('role_id')}>
              {ROLE_IDS.map((id) => (
                <MenuItem key={id} value={id}>
                  {ROLE_LABELS[roleFromId(id)]}
                </MenuItem>
              ))}
            </TextField>
            <TextField label="User type" select {...field('user_type')}>
              {USER_TYPES.map((type) => (
                <MenuItem key={type} value={type}>
                  {type}
                </MenuItem>
              ))}
            </TextField>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Adding…' : 'Add user'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}

export function PasswordDialog({ user, onSave, onClose, onDone }) {
  const [password, setPassword] = useState('')
  const { submitting, error, submit } = useSubmit(() => onSave(user.user_id, password), onDone)

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="xs">
      <Box component="form" onSubmit={submit}>
        <DialogTitle>Reset password for {user.username}</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <TextField
            label="New password"
            type="password"
            autoComplete="new-password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
            autoFocus
            fullWidth
          />
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Saving…' : 'Save password'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}

export function ConfirmDialog({ title, message, confirmLabel, onConfirm, onClose, onDone }) {
  const { submitting, error, submit } = useSubmit(onConfirm, onDone)

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="xs">
      <DialogTitle>{title}</DialogTitle>
      <DialogContent dividers>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}
        <DialogContentText sx={{ color: 'text.primary' }}>{message}</DialogContentText>
      </DialogContent>
      <DialogActions>
        <Button color="inherit" onClick={onClose}>
          Cancel
        </Button>
        <Button variant="contained" color="error" onClick={() => submit()} disabled={submitting}>
          {confirmLabel}
        </Button>
      </DialogActions>
    </Dialog>
  )
}
