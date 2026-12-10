import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Chip,
  IconButton,
  LinearProgress,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
  Typography,
} from '@mui/material'
import BlockIcon from '@mui/icons-material/Block'
import DeleteIcon from '@mui/icons-material/Delete'
import KeyIcon from '@mui/icons-material/Key'
import PersonAddIcon from '@mui/icons-material/PersonAdd'
import { getErrorMessage } from '../../api/client'
import { roles, users } from '../../api/admin'
import { useAuth } from '../../auth/useAuth'
import ConfirmDialog from './ConfirmDialog'
import { AddUserDialog, PasswordDialog } from './UserDialogs'
import { useAllItems } from './useAllItems'

const PAGE_SIZE = 15
const COLUMNS = ['ID', 'Username', 'Name', 'Email', 'Role', 'Type', 'Status', 'Created', '']

export default function UsersPage({ page }) {
  const { user: currentUser } = useAuth()
  const [skip, setSkip] = useState(0)
  const [reloadCount, setReloadCount] = useState(0)
  const [result, setResult] = useState({ key: null, error: '', items: [], hasMore: false })
  const [dialog, setDialog] = useState(null)
  const [notice, setNotice] = useState('')
  const roleList = useAllItems(roles.listAll, 0, 'Could not load roles')
  const roleTitles = Object.fromEntries(roleList.items.map((role) => [role.role_id, role.role_title]))

  const key = `${skip}-${reloadCount}`

  useEffect(() => {
    let ignore = false
    users
      .list({ skip, limit: PAGE_SIZE })
      .then(({ items, hasMore }) => {
        if (!ignore) setResult({ key, error: '', items, hasMore })
      })
      .catch((error) => {
        if (!ignore) setResult({ key, error: getErrorMessage(error, 'Could not load users'), items: [], hasMore: false })
      })
    return () => {
      ignore = true
    }
  }, [key, skip])

  const loading = result.key !== key
  const Icon = page.icon

  function finish(message) {
    setDialog(null)
    setNotice(message)
    setReloadCount((count) => count + 1)
  }

  function openConfirm(kind, target) {
    const isSuspend = kind === 'suspend'
    setDialog({
      kind: 'confirm',
      title: isSuspend ? `Suspend ${target.username}?` : `Remove ${target.username}?`,
      message: isSuspend
        ? 'They are signed out straight away and can no longer log in. Their history is kept.'
        : 'This permanently deletes the account. Users who are referenced by other records (for example, ones they created or logged) cannot be removed; suspend them instead.',
      confirmLabel: isSuspend ? 'Suspend' : 'Remove',
      onConfirm: () => (isSuspend ? users.suspend(target.user_id) : users.remove(target.user_id)),
      done: isSuspend ? `${target.username} was suspended.` : `${target.username} was removed.`,
    })
  }

  return (
    <>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 2, mb: 1 }}>
        <Typography variant="h4" component="h1" sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          <Icon color="primary" fontSize="large" />
          {page.title}
        </Typography>
        <Button variant="contained" startIcon={<PersonAddIcon />} onClick={() => setDialog({ kind: 'add' })}>
          Add user
        </Button>
      </Box>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        {page.description}
      </Typography>

      {notice && (
        <Alert severity="success" onClose={() => setNotice('')} sx={{ mb: 2 }}>
          {notice}
        </Alert>
      )}
      {!loading && result.error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {result.error}
        </Alert>
      )}

      <Paper variant="outlined">
        {loading && <LinearProgress />}
        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                {COLUMNS.map((column) => (
                  <TableCell key={column} sx={{ fontWeight: 700 }}>
                    {column}
                  </TableCell>
                ))}
              </TableRow>
            </TableHead>
            <TableBody>
              {result.items.map((row) => {
                const isSelf = row.username === currentUser?.username
                return (
                  <TableRow key={row.user_id}>
                    <TableCell>{row.user_id}</TableCell>
                    <TableCell sx={{ fontWeight: 700 }}>{row.username}</TableCell>
                    <TableCell>
                      {row.first_name} {row.last_name}
                    </TableCell>
                    <TableCell>{row.email}</TableCell>
                    <TableCell>{roleTitles[row.role_id] ?? `Role ${row.role_id}`}</TableCell>
                    <TableCell>{row.user_type}</TableCell>
                    <TableCell>
                      <Chip
                        label={row.is_active ? 'Active' : 'Suspended'}
                        size="small"
                        color={row.is_active ? 'success' : 'default'}
                      />
                    </TableCell>
                    <TableCell sx={{ whiteSpace: 'nowrap' }}>{new Date(row.created_at).toLocaleDateString()}</TableCell>
                    <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                      <Tooltip title="Reset password">
                        <IconButton aria-label={`Reset password for ${row.username}`} onClick={() => setDialog({ kind: 'password', user: row })}>
                          <KeyIcon />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title={isSelf ? "You can't suspend yourself" : 'Suspend'}>
                        <span>
                          <IconButton
                            aria-label={`Suspend ${row.username}`}
                            disabled={isSelf || !row.is_active}
                            onClick={() => openConfirm('suspend', row)}
                          >
                            <BlockIcon />
                          </IconButton>
                        </span>
                      </Tooltip>
                      <Tooltip title={isSelf ? "You can't remove yourself" : 'Remove'}>
                        <span>
                          <IconButton aria-label={`Remove ${row.username}`} disabled={isSelf} onClick={() => openConfirm('remove', row)}>
                            <DeleteIcon />
                          </IconButton>
                        </span>
                      </Tooltip>
                    </TableCell>
                  </TableRow>
                )
              })}
              {!loading && !result.error && result.items.length === 0 && (
                <TableRow>
                  <TableCell colSpan={COLUMNS.length} align="center" sx={{ py: 4, color: 'text.secondary' }}>
                    No users on this page.
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
        <Box sx={{ display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: 2, p: 1.5 }}>
          <Typography variant="body2">
            {result.items.length ? `${skip + 1}–${skip + result.items.length}` : ''}
          </Typography>
          <Button color="inherit" disabled={skip === 0 || loading} onClick={() => setSkip(Math.max(0, skip - PAGE_SIZE))}>
            Previous
          </Button>
          <Button color="inherit" disabled={!result.hasMore || loading} onClick={() => setSkip(skip + PAGE_SIZE)}>
            Next
          </Button>
        </Box>
      </Paper>

      {dialog?.kind === 'add' && (
        <AddUserDialog
          roles={roleList.items}
          onCreate={users.create}
          onClose={() => setDialog(null)}
          onDone={(created) => finish(`${created.username} was added.`)}
        />
      )}
      {dialog?.kind === 'password' && (
        <PasswordDialog
          user={dialog.user}
          onSave={users.updatePassword}
          onClose={() => setDialog(null)}
          onDone={() => finish(`The password for ${dialog.user.username} was reset.`)}
        />
      )}
      {dialog?.kind === 'confirm' && (
        <ConfirmDialog
          title={dialog.title}
          message={dialog.message}
          confirmLabel={dialog.confirmLabel}
          onConfirm={dialog.onConfirm}
          onClose={() => setDialog(null)}
          onDone={() => finish(dialog.done)}
        />
      )}
    </>
  )
}
