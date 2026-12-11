import { useCallback, useState } from 'react'
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  IconButton,
  List,
  ListItem,
  ListItemText,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material'
import PersonRemoveIcon from '@mui/icons-material/PersonRemove'
import { getErrorMessage } from '../../api/client'
import { useAllItems } from '../admin/useAllItems'
import { userLabel, useUserDirectory } from './useUserDirectory'

// Lists the people on a project or deliverable, and adds or removes them when canManage.
// list/add/remove take the owner's id first, so they can be the stable API functions themselves.
export default function PeopleDialog({ title, emptyText, ownerId, list, add, remove, canManage, onClose }) {
  const [reloadCount, setReloadCount] = useState(0)
  const [selected, setSelected] = useState(null)
  const [typedId, setTypedId] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const load = useCallback(() => list(ownerId), [list, ownerId])
  const people = useAllItems(load, reloadCount, 'Could not load people')
  const directory = useUserDirectory()

  const run = useCallback(async (action) => {
    setBusy(true)
    setError('')
    try {
      await action()
      setSelected(null)
      setTypedId('')
      setReloadCount((count) => count + 1)
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setBusy(false)
    }
  }, [])

  const memberIds = new Set(people.items.map((person) => person.user_id))
  const candidates = directory.users.filter((person) => !memberIds.has(person.user_id))
  const userIdToAdd = directory.canList ? selected?.user_id : Number(typedId) || null

  function submit(event) {
    event.preventDefault()
    if (userIdToAdd) run(() => add(ownerId, userIdToAdd))
  }

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <DialogTitle>{title}</DialogTitle>
      <DialogContent dividers>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}
        {people.error && <Alert severity="error">{people.error}</Alert>}
        {people.loading && <CircularProgress size={24} sx={{ my: 2 }} />}
        {!people.loading && !people.error && people.items.length === 0 && (
          <Typography color="text.secondary">{emptyText}</Typography>
        )}
        <List dense>
          {people.items.map((person) => (
            <ListItem
              key={person.user_id}
              disableGutters
              secondaryAction={
                canManage && (
                  <Tooltip title="Remove">
                    <IconButton
                      edge="end"
                      aria-label={`Remove ${person.username}`}
                      disabled={busy}
                      onClick={() => run(() => remove(ownerId, person.user_id))}
                    >
                      <PersonRemoveIcon />
                    </IconButton>
                  </Tooltip>
                )
              }
            >
              <ListItemText primary={userLabel(person)} secondary={person.email} />
            </ListItem>
          ))}
        </List>

        {canManage && (
          <Box component="form" onSubmit={submit} sx={{ display: 'flex', gap: 1, alignItems: 'center', mt: 2 }}>
            {directory.canList ? (
              <Autocomplete
                options={candidates}
                value={selected}
                onChange={(_, value) => setSelected(value)}
                getOptionLabel={userLabel}
                isOptionEqualToValue={(option, value) => option.user_id === value.user_id}
                renderInput={(params) => <TextField {...params} label="Add person" size="small" />}
                sx={{ flex: 1 }}
              />
            ) : (
              <TextField
                label="User ID"
                type="number"
                size="small"
                value={typedId}
                onChange={(event) => setTypedId(event.target.value)}
                slotProps={{ htmlInput: { min: 1 } }}
                sx={{ flex: 1 }}
              />
            )}
            <Button type="submit" variant="contained" disabled={busy || !userIdToAdd}>
              Add
            </Button>
          </Box>
        )}
      </DialogContent>
      <DialogActions>
        <Button color="inherit" onClick={onClose}>
          Close
        </Button>
      </DialogActions>
    </Dialog>
  )
}
