import { useCallback, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Alert, Box, Button, Chip, IconButton, MenuItem, Paper, TableCell, TableRow, TextField, Tooltip, Typography } from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import DeleteIcon from '@mui/icons-material/Delete'
import EditIcon from '@mui/icons-material/Edit'
import GroupIcon from '@mui/icons-material/Group'
import { deliverables, projects } from '../../api/research'
import { useAuth } from '../../auth/useAuth'
import TableShell from '../../components/TableShell'
import ConfirmDialog from '../admin/ConfirmDialog'
import { useAllItems } from '../admin/useAllItems'
import DeliverableDialog from './DeliverableDialog'
import { formatDate } from './format'
import PeopleDialog from './PeopleDialog'

const COLUMNS = ['Deliverable', 'Status', 'Start', 'Due', 'Completed', 'Notes', '']

const STATUS_COLORS = { Complete: 'success', 'In-progress': 'info', 'Not started': 'default', Abandoned: 'warning' }

const noDeliverables = () => Promise.resolve([])

export default function DeliverablesPage({ page }) {
  const { user } = useAuth()
  const canManage = Boolean(user?.permissions?.includes('manage_deliverables'))
  const [searchParams, setSearchParams] = useSearchParams()
  const [reloadCount, setReloadCount] = useState(0)
  const [dialog, setDialog] = useState(null)
  const [notice, setNotice] = useState('')
  const projectList = useAllItems(projects.listAll, 0, 'Could not load projects')
  const Icon = page.icon

  const requestedId = Number(searchParams.get('project')) || null
  const project =
    projectList.items.find((item) => item.research_id === requestedId) ?? (requestedId ? null : projectList.items[0]) ?? null
  const researchId = project?.research_id ?? null

  const loadDeliverables = useCallback(() => (researchId ? deliverables.listFor(researchId) : noDeliverables()), [researchId])
  const list = useAllItems(loadDeliverables, `${researchId}-${reloadCount}`, 'Could not load deliverables')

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
        {canManage && (
          <Button variant="contained" startIcon={<AddIcon />} disabled={!researchId} onClick={() => setDialog({ kind: 'edit' })}>
            Add deliverable
          </Button>
        )}
      </Box>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        {page.description}
      </Typography>

      {projectList.error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {projectList.error}
        </Alert>
      )}
      {!projectList.loading && !projectList.error && projectList.items.length === 0 && (
        <Paper variant="outlined" sx={{ p: 4, textAlign: 'center', borderStyle: 'dashed', mb: 2 }}>
          <Typography color="text.secondary">There are no projects yet. Deliverables belong to a project, so add one first.</Typography>
        </Paper>
      )}
      {requestedId && !projectList.loading && !project && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          Project {requestedId} doesn&apos;t exist. Pick another one below.
        </Alert>
      )}

      {projectList.items.length > 0 && (
        <TextField
          select
          label="Project"
          size="small"
          value={researchId ?? ''}
          onChange={(event) => setSearchParams({ project: event.target.value })}
          sx={{ minWidth: 280, mb: 2 }}
        >
          {projectList.items.map((item) => (
            <MenuItem key={item.research_id} value={item.research_id}>
              {item.project_title}
            </MenuItem>
          ))}
        </TextField>
      )}

      {notice && (
        <Alert severity="success" onClose={() => setNotice('')} sx={{ mb: 2 }}>
          {notice}
        </Alert>
      )}

      {researchId && (
        <TableShell columns={COLUMNS} list={list} emptyText="This project has no deliverables yet.">
          {list.items.map((deliverable) => (
            <TableRow key={deliverable.deliverable_id} sx={{ verticalAlign: 'top' }}>
              <TableCell>
                <Typography sx={{ fontWeight: 700 }}>{deliverable.title}</Typography>
                {deliverable.deliverable_desc && (
                  <Typography variant="body2" color="text.secondary">
                    {deliverable.deliverable_desc}
                  </Typography>
                )}
              </TableCell>
              <TableCell>
                <Chip label={deliverable.completion_status} size="small" color={STATUS_COLORS[deliverable.completion_status]} />
              </TableCell>
              <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatDate(deliverable.started_on)}</TableCell>
              <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatDate(deliverable.original_due)}</TableCell>
              <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatDate(deliverable.completion_date)}</TableCell>
              <TableCell>
                <Typography variant="body2">{deliverable.notes}</Typography>
              </TableCell>
              <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                <Tooltip title="Assignees">
                  <IconButton
                    aria-label={`Assignees for ${deliverable.title}`}
                    onClick={() => setDialog({ kind: 'assignees', deliverable })}
                  >
                    <GroupIcon />
                  </IconButton>
                </Tooltip>
                {canManage && (
                  <>
                    <Tooltip title="Edit">
                      <IconButton aria-label={`Edit ${deliverable.title}`} onClick={() => setDialog({ kind: 'edit', deliverable })}>
                        <EditIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Delete">
                      <IconButton aria-label={`Delete ${deliverable.title}`} onClick={() => setDialog({ kind: 'delete', deliverable })}>
                        <DeleteIcon />
                      </IconButton>
                    </Tooltip>
                  </>
                )}
              </TableCell>
            </TableRow>
          ))}
        </TableShell>
      )}

      {dialog?.kind === 'edit' && (
        <DeliverableDialog
          researchId={researchId}
          deliverable={dialog.deliverable}
          onClose={() => setDialog(null)}
          onDone={(saved) => finish(`${saved.title} was ${dialog.deliverable ? 'updated' : 'added'}.`)}
        />
      )}
      {dialog?.kind === 'assignees' && (
        <PeopleDialog
          title={`${dialog.deliverable.title}: assignees`}
          emptyText="No one is assigned yet."
          ownerId={dialog.deliverable.deliverable_id}
          list={deliverables.listAssignees}
          add={deliverables.assign}
          remove={deliverables.unassign}
          canManage={canManage}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog?.kind === 'delete' && (
        <ConfirmDialog
          title={`Delete ${dialog.deliverable.title}?`}
          message="Its assignments and literature are removed too. A deliverable that experiments still refer to can't be deleted."
          confirmLabel="Delete"
          onConfirm={() => deliverables.remove(dialog.deliverable.deliverable_id)}
          onClose={() => setDialog(null)}
          onDone={() => finish(`${dialog.deliverable.title} was deleted.`)}
        />
      )}
    </>
  )
}
