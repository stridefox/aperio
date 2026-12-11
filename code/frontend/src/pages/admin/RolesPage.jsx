import { useState } from 'react'
import { Alert, Box, Button, Chip, IconButton, TableCell, TableRow, Tooltip, Typography } from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import DeleteIcon from '@mui/icons-material/Delete'
import VisibilityIcon from '@mui/icons-material/Visibility'
import { roles } from '../../api/admin'
import TableShell from '../../components/TableShell'
import ConfirmDialog from './ConfirmDialog'
import { AddRoleDialog, RoleDetailsDialog } from './RoleDialogs'
import { useAllItems } from './useAllItems'

const COLUMNS = ['ID', 'Role', 'Description', 'Status', 'Created', '']

export default function RolesPage({ page }) {
  const [reloadCount, setReloadCount] = useState(0)
  const [dialog, setDialog] = useState(null)
  const [notice, setNotice] = useState('')
  const list = useAllItems(roles.listAll, reloadCount, 'Could not load roles')
  const Icon = page.icon

  function finish(message) {
    setDialog(null)
    setNotice(message)
    setReloadCount((count) => count + 1)
  }

  return (
    <>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 2, mb: 1 }}>
        <Typography variant="h4" component="h1" sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          <Icon color="primary" fontSize="large" />
          {page.title}
        </Typography>
        <Button variant="contained" startIcon={<AddIcon />} onClick={() => setDialog({ kind: 'add' })}>
          Add role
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

      <TableShell columns={COLUMNS} list={list} emptyText="No roles yet.">
        {list.items.map((role) => (
          <TableRow key={role.role_id}>
            <TableCell>{role.role_id}</TableCell>
            <TableCell sx={{ fontWeight: 700, whiteSpace: 'nowrap' }}>{role.role_title}</TableCell>
            <TableCell>{role.role_description}</TableCell>
            <TableCell>{role.is_critical && <Chip label="Critical" size="small" color="warning" />}</TableCell>
            <TableCell sx={{ whiteSpace: 'nowrap' }}>{new Date(role.created_at).toLocaleDateString()}</TableCell>
            <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
              <Tooltip title="View permissions">
                <IconButton aria-label={`View permissions for ${role.role_title}`} onClick={() => setDialog({ kind: 'details', role })}>
                  <VisibilityIcon />
                </IconButton>
              </Tooltip>
              <Tooltip title={role.is_critical ? "Critical roles can't be deleted" : 'Delete'}>
                <span>
                  <IconButton
                    aria-label={`Delete ${role.role_title}`}
                    disabled={role.is_critical}
                    onClick={() => setDialog({ kind: 'delete', role })}
                  >
                    <DeleteIcon />
                  </IconButton>
                </span>
              </Tooltip>
            </TableCell>
          </TableRow>
        ))}
      </TableShell>

      {dialog?.kind === 'add' && (
        <AddRoleDialog onClose={() => setDialog(null)} onDone={(created) => finish(`${created.role.role_title} was added.`)} />
      )}
      {dialog?.kind === 'details' && <RoleDetailsDialog role={dialog.role} onClose={() => setDialog(null)} />}
      {dialog?.kind === 'delete' && (
        <ConfirmDialog
          title={`Delete ${dialog.role.role_title}?`}
          message="Its permission grants are removed too. A role that users still have can't be deleted; move them to another role first."
          confirmLabel="Delete"
          onConfirm={() => roles.remove(dialog.role.role_id)}
          onClose={() => setDialog(null)}
          onDone={() => finish(`${dialog.role.role_title} was deleted.`)}
        />
      )}
    </>
  )
}
