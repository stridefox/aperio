import { useCallback, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Alert, Box, Button, Chip, IconButton, Link, MenuItem, Paper, TableCell, TableRow, TextField, Tooltip, Typography } from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import DeleteIcon from '@mui/icons-material/Delete'
import EditIcon from '@mui/icons-material/Edit'
import { deliverables, literatures, projects } from '../../api/research'
import { useAuth } from '../../auth/useAuth'
import TableShell from '../../components/TableShell'
import ConfirmDialog from '../admin/ConfirmDialog'
import { useAllItems } from '../admin/useAllItems'
import AuthorDialog from './AuthorDialog'
import { authorName, isUrl } from './literature'
import LiteratureDialog from './LiteratureDialog'

const COLUMNS = ['Work', 'Authors', 'Source', 'Deliverable', '']

const none = () => Promise.resolve([])

export default function LiteraturesPage({ page }) {
  const { user } = useAuth()
  const canManage = Boolean(user?.permissions?.includes('manage_literature'))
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
  const deliverableId = Number(searchParams.get('deliverable')) || null

  const loadDeliverables = useCallback(() => (researchId ? deliverables.listFor(researchId) : none()), [researchId])
  const deliverableList = useAllItems(loadDeliverables, `${researchId}`, 'Could not load deliverables')

  const loadWorks = useCallback(() => {
    if (deliverableId) return literatures.listForDeliverable(deliverableId)
    return researchId ? literatures.listForProject(researchId) : none()
  }, [researchId, deliverableId])
  const list = useAllItems(loadWorks, `${researchId}-${deliverableId}-${reloadCount}`, 'Could not load literature')

  function finish(message) {
    setDialog(null)
    setNotice(message)
    setReloadCount((count) => count + 1)
  }

  const hasDeliverables = deliverableList.items.length > 0

  return (
    <>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 2, mb: 1 }}>
        <Typography variant="h4" component="h1" sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
          <Icon color="primary" fontSize="large" />
          {page.title}
        </Typography>
        {canManage && (
          <Button variant="contained" startIcon={<AddIcon />} disabled={!hasDeliverables} onClick={() => setDialog({ kind: 'edit' })}>
            Add literature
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
      {deliverableList.error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {deliverableList.error}
        </Alert>
      )}
      {!projectList.loading && !projectList.error && projectList.items.length === 0 && (
        <Paper variant="outlined" sx={{ p: 4, textAlign: 'center', borderStyle: 'dashed', mb: 2 }}>
          <Typography color="text.secondary">There are no projects yet. Literature belongs to a project&apos;s deliverable, so add those first.</Typography>
        </Paper>
      )}
      {requestedId && !projectList.loading && !project && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          Project {requestedId} doesn&apos;t exist. Pick another one below.
        </Alert>
      )}
      {researchId && !deliverableList.loading && !deliverableList.error && !hasDeliverables && (
        <Alert severity="info" sx={{ mb: 2 }}>
          This project has no deliverables yet. Literature is filed under a deliverable, so add one on the Deliverables page first.
        </Alert>
      )}

      {projectList.items.length > 0 && (
        <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mb: 2 }}>
          <TextField
            select
            label="Project"
            size="small"
            value={researchId ?? ''}
            onChange={(event) => setSearchParams({ project: event.target.value })}
            sx={{ minWidth: 280 }}
          >
            {projectList.items.map((item) => (
              <MenuItem key={item.research_id} value={item.research_id}>
                {item.project_title}
              </MenuItem>
            ))}
          </TextField>
          {hasDeliverables && (
            <TextField
              select
              label="Deliverable"
              size="small"
              value={deliverableId ?? ''}
              onChange={(event) =>
                setSearchParams(event.target.value ? { project: researchId, deliverable: event.target.value } : { project: researchId })
              }
              slotProps={{ inputLabel: { shrink: true }, select: { displayEmpty: true } }}
              sx={{ minWidth: 240 }}
            >
              <MenuItem value="">All deliverables</MenuItem>
              {deliverableList.items.map((item) => (
                <MenuItem key={item.deliverable_id} value={item.deliverable_id}>
                  {item.title}
                </MenuItem>
              ))}
            </TextField>
          )}
        </Box>
      )}

      {notice && (
        <Alert severity="success" onClose={() => setNotice('')} sx={{ mb: 2 }}>
          {notice}
        </Alert>
      )}

      {researchId && (
        <TableShell columns={COLUMNS} list={list} emptyText="No literature is filed here yet.">
          {list.items.map((work) => (
            <TableRow key={work.doi} sx={{ verticalAlign: 'top' }}>
              <TableCell>
                <Typography sx={{ fontWeight: 700 }}>{work.title}</Typography>
                <Link variant="body2" href={`https://doi.org/${work.doi}`} target="_blank" rel="noreferrer">
                  {work.doi}
                </Link>
              </TableCell>
              <TableCell>
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                  {work.authors.length === 0 && (
                    <Typography variant="body2" color="text.secondary">
                      —
                    </Typography>
                  )}
                  {work.authors.map((author) => (
                    <Tooltip key={author.author_id} title={author.profession ?? ''} describeChild>
                      <Chip
                        size="small"
                        label={authorName(author)}
                        onClick={canManage ? () => setDialog({ kind: 'author', author }) : undefined}
                      />
                    </Tooltip>
                  ))}
                </Box>
              </TableCell>
              <TableCell sx={{ maxWidth: 260, overflowWrap: 'anywhere' }}>
                {isUrl(work.source) ? (
                  <Link variant="body2" href={work.source} target="_blank" rel="noreferrer">
                    {work.source}
                  </Link>
                ) : (
                  <Typography variant="body2">{work.source ?? '—'}</Typography>
                )}
              </TableCell>
              <TableCell>
                <Typography variant="body2">{work.deliverable_title}</Typography>
              </TableCell>
              <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                {canManage && (
                  <>
                    <Tooltip title="Edit">
                      <IconButton aria-label={`Edit ${work.title}`} onClick={() => setDialog({ kind: 'edit', work })}>
                        <EditIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Delete">
                      <IconButton aria-label={`Delete ${work.title}`} onClick={() => setDialog({ kind: 'delete', work })}>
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
        <LiteratureDialog
          work={dialog.work}
          deliverableOptions={deliverableList.items}
          defaultDeliverableId={deliverableId ?? deliverableList.items[0]?.deliverable_id}
          onClose={() => setDialog(null)}
          onDone={(saved) => finish(`${saved.title} was ${dialog.work ? 'updated' : 'added'}.`)}
        />
      )}
      {dialog?.kind === 'author' && (
        <AuthorDialog
          author={dialog.author}
          onClose={() => setDialog(null)}
          onDone={(saved) => finish(`${authorName(saved)} was updated.`)}
        />
      )}
      {dialog?.kind === 'delete' && (
        <ConfirmDialog
          title={`Delete ${dialog.work.title}?`}
          message="Its author attributions are removed too. The authors stay on file."
          confirmLabel="Delete"
          onConfirm={() => literatures.remove(dialog.work.doi)}
          onClose={() => setDialog(null)}
          onDone={() => finish(`${dialog.work.title} was deleted.`)}
        />
      )}
    </>
  )
}
