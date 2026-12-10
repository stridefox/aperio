import { Box, Chip, TableCell, TableRow, Typography } from '@mui/material'
import { permissions } from '../../api/admin'
import TableShell from '../../components/TableShell'
import { useAllItems } from './useAllItems'

const COLUMNS = ['ID', 'Permission', 'What it allows', 'Status', 'Created']

export default function PermissionsPage({ page }) {
  const list = useAllItems(permissions.listAll, 0, 'Could not load permissions')
  const Icon = page.icon

  return (
    <>
      <Typography variant="h4" component="h1" sx={{ display: 'flex', alignItems: 'center', gap: 1.5, mb: 1 }}>
        <Icon color="primary" fontSize="large" />
        {page.title}
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        {page.description}. Permissions are built into the platform; choose which ones a role grants when you add it on the
        Roles page.
      </Typography>

      <TableShell columns={COLUMNS} list={list} emptyText="No permissions found.">
        {list.items.map((permission) => (
          <TableRow key={permission.permission_id}>
            <TableCell>{permission.permission_id}</TableCell>
            <TableCell>
              <Box component="span" sx={{ fontFamily: 'monospace', fontWeight: 700 }}>
                {permission.permission_name}
              </Box>
            </TableCell>
            <TableCell>{permission.permission_description}</TableCell>
            <TableCell>{permission.is_critical && <Chip label="Critical" size="small" color="warning" />}</TableCell>
            <TableCell sx={{ whiteSpace: 'nowrap' }}>{new Date(permission.created_at).toLocaleDateString()}</TableCell>
          </TableRow>
        ))}
      </TableShell>
    </>
  )
}
