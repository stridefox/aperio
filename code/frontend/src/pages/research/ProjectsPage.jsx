import { useState } from 'react'
import { Link as RouterLink } from 'react-router-dom'
import { Alert, Box, Button, Chip, IconButton, TableCell, TableRow, Tooltip, Typography } from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import AssignmentIcon from '@mui/icons-material/Assignment'
import DeleteIcon from '@mui/icons-material/Delete'
import EditIcon from '@mui/icons-material/Edit'
import GroupIcon from '@mui/icons-material/Group'
import { projects } from '../../api/research'
import { useAuth } from '../../auth/useAuth'
import TableShell from '../../components/TableShell'
import ConfirmDialog from '../admin/ConfirmDialog'
import { useAllItems } from '../admin/useAllItems'
import { formatDate } from './format'
import PeopleDialog from './PeopleDialog'
import ProjectDialog from './ProjectDialog'
import { useUserDirectory } from './useUserDirectory'

const COLUMNS = ['ID', 'Project', 'Lead', 'Start', 'Expected end', 'Status', '']

function ProjectStatus({ project }) {
  if (project.actual_end_time) return <Chip label={`Ended ${formatDate(project.actual_end_time)}`} size="small" />
  if (project.is_tentative) return <Chip label="Tentative" size="small" color="warning" />
  return <Chip label="Active" size="small" color="success" />
}

export default function ProjectsPage({ page }) {
  const { user } = useAuth()
  const canManage = Boolean(user?.permissions?.includes('manage_research'))
  const [reloadCount, setReloadCount] = useState(0)
  const [dialog, setDialog] = useState(null)
  const [notice, setNotice] = useState('')
  const list = useAllItems(projects.listAll, reloadCount, 'Could not load projects')
  const { nameOf } = useUserDirectory()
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
        {canManage && (
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => setDialog({ kind: 'edit' })}>
            Add project
          </Button>
        )}
      </Box>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        {page.description}
      </Typography>

      {notice && (
        <Alert severity="success" onClose={() => setNotice('')} sx={{ mb: 2 }}>
          {notice}
        </Alert>
      )}

      <TableShell columns={COLUMNS} list={list} emptyText="No projects yet.">
        {list.items.map((project) => (
          <TableRow key={project.research_id}>
            <TableCell>{project.research_id}</TableCell>
            <TableCell>
              <Typography sx={{ fontWeight: 700 }}>{project.project_title}</Typography>
              {project.description && (
                <Typography variant="body2" color="text.secondary">
                  {project.description}
                </Typography>
              )}
            </TableCell>
            <TableCell sx={{ whiteSpace: 'nowrap' }}>{nameOf(project.started_by)}</TableCell>
            <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatDate(project.started_on)}</TableCell>
            <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatDate(project.expected_end_time)}</TableCell>
            <TableCell>
              <ProjectStatus project={project} />
            </TableCell>
            <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
              <Tooltip title="Deliverables">
                <IconButton
                  component={RouterLink}
                  to={`/research/deliverables?project=${project.research_id}`}
                  aria-label={`Deliverables for ${project.project_title}`}
                >
                  <AssignmentIcon />
                </IconButton>
              </Tooltip>
              <Tooltip title="Team">
                <IconButton aria-label={`Team for ${project.project_title}`} onClick={() => setDialog({ kind: 'team', project })}>
                  <GroupIcon />
                </IconButton>
              </Tooltip>
              {canManage && (
                <>
                  <Tooltip title="Edit">
                    <IconButton aria-label={`Edit ${project.project_title}`} onClick={() => setDialog({ kind: 'edit', project })}>
                      <EditIcon />
                    </IconButton>
                  </Tooltip>
                  <Tooltip title="Delete">
                    <IconButton aria-label={`Delete ${project.project_title}`} onClick={() => setDialog({ kind: 'delete', project })}>
                      <DeleteIcon />
                    </IconButton>
                  </Tooltip>
                </>
              )}
            </TableCell>
          </TableRow>
        ))}
      </TableShell>

      {dialog?.kind === 'edit' && (
        <ProjectDialog
          project={dialog.project}
          onClose={() => setDialog(null)}
          onDone={(saved) => finish(`${saved.project_title} was ${dialog.project ? 'updated' : 'added'}.`)}
        />
      )}
      {dialog?.kind === 'team' && (
        <PeopleDialog
          title={`${dialog.project.project_title}: team`}
          emptyText="No one is on this project yet."
          ownerId={dialog.project.research_id}
          list={projects.listMembers}
          add={projects.addMember}
          remove={projects.removeMember}
          canManage={canManage}
          onClose={() => setDialog(null)}
        />
      )}
      {dialog?.kind === 'delete' && (
        <ConfirmDialog
          title={`Delete ${dialog.project.project_title}?`}
          message="Its deliverables, team assignments and experiments are deleted too. This can't be undone."
          confirmLabel="Delete"
          onConfirm={() => projects.remove(dialog.project.research_id)}
          onClose={() => setDialog(null)}
          onDone={() => finish(`${dialog.project.project_title} was deleted.`)}
        />
      )}
    </>
  )
}
