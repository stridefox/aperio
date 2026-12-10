import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Checkbox,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControlLabel,
  FormGroup,
  List,
  ListItem,
  ListItemText,
  Switch,
  TextField,
  Typography,
} from '@mui/material'
import { getErrorMessage } from '../../api/client'
import { permissions, roles } from '../../api/admin'
import { useAllItems } from './useAllItems'
import { useSubmit } from './useSubmit'

function PermissionLabel({ permission }) {
  return (
    <Box>
      <Typography component="span" sx={{ fontFamily: 'monospace', fontWeight: 700 }}>
        {permission.permission_name}
      </Typography>
      <Typography variant="body2" color="text.secondary">
        {permission.permission_description}
      </Typography>
    </Box>
  )
}

const EMPTY_ROLE = { role_title: '', role_description: '', is_critical: false, permissions: [] }

export function AddRoleDialog({ onClose, onDone }) {
  const [form, setForm] = useState(EMPTY_ROLE)
  const permissionList = useAllItems(permissions.listAll, 0, 'Could not load permissions')
  const { submitting, error, submit } = useSubmit(() => roles.create(form), onDone)

  function togglePermission(permissionId) {
    const selected = form.permissions.includes(permissionId)
      ? form.permissions.filter((id) => id !== permissionId)
      : [...form.permissions, permissionId]
    setForm({ ...form, permissions: selected })
  }

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <Box component="form" onSubmit={submit}>
        <DialogTitle>Add role</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <TextField
            label="Title"
            value={form.role_title}
            onChange={(event) => setForm({ ...form, role_title: event.target.value })}
            slotProps={{ htmlInput: { maxLength: 30 } }}
            required
            autoFocus
            fullWidth
            margin="dense"
          />
          <TextField
            label="Description"
            value={form.role_description}
            onChange={(event) => setForm({ ...form, role_description: event.target.value })}
            required
            fullWidth
            multiline
            minRows={2}
            margin="dense"
          />
          <FormControlLabel
            control={<Switch checked={form.is_critical} onChange={(event) => setForm({ ...form, is_critical: event.target.checked })} />}
            label="Critical (can't be deleted)"
            sx={{ mt: 1 }}
          />

          <Typography variant="subtitle1" sx={{ fontWeight: 700, mt: 2 }}>
            Permissions ({form.permissions.length} selected)
          </Typography>
          {permissionList.loading && <CircularProgress size={24} sx={{ my: 2 }} />}
          {permissionList.error && <Alert severity="error">{permissionList.error}</Alert>}
          <FormGroup>
            {permissionList.items.map((permission) => (
              <FormControlLabel
                key={permission.permission_id}
                control={
                  <Checkbox
                    checked={form.permissions.includes(permission.permission_id)}
                    onChange={() => togglePermission(permission.permission_id)}
                  />
                }
                label={<PermissionLabel permission={permission} />}
                sx={{ alignItems: 'flex-start', my: 0.5, '& .MuiCheckbox-root': { pt: 0.5 } }}
              />
            ))}
          </FormGroup>
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Adding…' : 'Add role'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}

export function RoleDetailsDialog({ role, onClose }) {
  const [result, setResult] = useState({ loading: true, error: '', permissions: [] })

  useEffect(() => {
    let ignore = false
    roles
      .get(role.role_id)
      .then((details) => {
        if (!ignore) setResult({ loading: false, error: '', permissions: details.permissions })
      })
      .catch((error) => {
        if (!ignore) setResult({ loading: false, error: getErrorMessage(error, 'Could not load this role'), permissions: [] })
      })
    return () => {
      ignore = true
    }
  }, [role.role_id])

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <DialogTitle>{role.role_title}</DialogTitle>
      <DialogContent dividers>
        <Typography color="text.secondary" sx={{ mb: 2 }}>
          {role.role_description}
        </Typography>
        <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>
          Permissions
        </Typography>
        {result.loading && <CircularProgress size={24} sx={{ my: 2 }} />}
        {result.error && <Alert severity="error">{result.error}</Alert>}
        {!result.loading && !result.error && result.permissions.length === 0 && (
          <Typography color="text.secondary" sx={{ mt: 1 }}>
            This role has no permissions.
          </Typography>
        )}
        <List dense>
          {result.permissions.map((permission) => (
            <ListItem key={permission.permission_id} disableGutters>
              <ListItemText primary={<PermissionLabel permission={permission} />} />
            </ListItem>
          ))}
        </List>
      </DialogContent>
      <DialogActions>
        <Button color="inherit" onClick={onClose}>
          Close
        </Button>
      </DialogActions>
    </Dialog>
  )
}
