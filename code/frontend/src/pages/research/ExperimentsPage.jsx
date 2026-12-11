import { useCallback, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Alert, Box, Button, Chip, IconButton, MenuItem, Paper, TableCell, TableRow, TextField, Tooltip, Typography } from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import DeleteIcon from '@mui/icons-material/Delete'
import EditIcon from '@mui/icons-material/Edit'
import TableChartIcon from '@mui/icons-material/TableChart'
import { deliverables, experiments, projects } from '../../api/research'
import { useAuth } from '../../auth/useAuth'
import TableShell from '../../components/TableShell'
import ConfirmDialog from '../admin/ConfirmDialog'
import { useAllItems } from '../admin/useAllItems'
import ExperimentDialog from './ExperimentDialog'
import { formatDate } from './format'
import ResultsDialog from './ResultsDialog'

const COLUMNS = ['Experiment', 'Method', 'Deliverable', 'Results', 'Updated', '']

const none = () => Promise.resolve([])

export default function ExperimentsPage({ page }) {
  const { user } = useAuth()
  const canManage = Boolean(user?.permissions?.includes('manage_experiments'))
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

  const loadExperiments = useCallback(() => {
    if (deliverableId) return experiments.listForDeliverable(deliverableId)
    return researchId ? experiments.listForProject(researchId) : none()
  }, [researchId, deliverableId])
  const list = useAllItems(loadExperiments, `${researchId}-${deliverableId}-${reloadCount}`, 'Could not load experiments')

  const reload = () => setReloadCount((count) => count + 1)
  function finish(message) {
    setDialog(null)
    setNotice(message)
    reload()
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
            Add experiment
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
          <Typography color="text.secondary">There are no projects yet. Experiments belong to a project&apos;s deliverable, so add those first.</Typography>
        </Paper>
      )}
      {requestedId && !projectList.loading && !project && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          Project {requestedId} doesn&apos;t exist. Pick another one below.
        </Alert>
      )}
      {researchId && !deliverableList.loading && !deliverableList.error && !hasDeliverables && (
        <Alert severity="info" sx={{ mb: 2 }}>
          This project has no deliverables yet. Experiments are filed under a deliverable, so add one on the Deliverables page first.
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
        <TableShell columns={COLUMNS} list={list} emptyText="No experiments are filed here yet.">
          {list.items.map((experiment) => (
            <TableRow key={experiment.experiment_id} sx={{ verticalAlign: 'top' }}>
              <TableCell>
                <Typography sx={{ fontWeight: 700 }}>{experiment.experiment_title}</Typography>
                <Typography variant="body2" color="text.secondary">
                  {experiment.experiment_desc}
                </Typography>
              </TableCell>
              <TableCell sx={{ maxWidth: 260 }}>
                <Typography variant="body2">{experiment.experiment_method}</Typography>
              </TableCell>
              <TableCell>
                <Typography variant="body2">{experiment.deliverable_title}</Typography>
              </TableCell>
              <TableCell>
                <Chip size="small" label={experiment.result_count} />
              </TableCell>
              <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatDate(experiment.updated_at ?? experiment.created_at)}</TableCell>
              <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                <Tooltip title="Results">
                  <IconButton aria-label={`Results for ${experiment.experiment_title}`} onClick={() => setDialog({ kind: 'results', experiment })}>
                    <TableChartIcon />
                  </IconButton>
                </Tooltip>
                {canManage && (
                  <>
                    <Tooltip title="Edit">
                      <IconButton aria-label={`Edit ${experiment.experiment_title}`} onClick={() => setDialog({ kind: 'edit', experiment })}>
                        <EditIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Delete">
                      <IconButton aria-label={`Delete ${experiment.experiment_title}`} onClick={() => setDialog({ kind: 'delete', experiment })}>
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
        <ExperimentDialog
          researchId={researchId}
          experiment={dialog.experiment}
          deliverableOptions={deliverableList.items}
          defaultDeliverableId={deliverableId ?? deliverableList.items[0]?.deliverable_id}
          onClose={() => setDialog(null)}
          onDone={(saved) => finish(`${saved.experiment_title} was ${dialog.experiment ? 'updated' : 'added'}.`)}
        />
      )}
      {dialog?.kind === 'results' && (
        <ResultsDialog experiment={dialog.experiment} canManage={canManage} onClose={() => setDialog(null)} onChanged={reload} />
      )}
      {dialog?.kind === 'delete' && (
        <ConfirmDialog
          title={`Delete ${dialog.experiment.experiment_title}?`}
          message={`Its ${dialog.experiment.result_count} result${dialog.experiment.result_count === 1 ? ' is' : 's are'} deleted too. The audit log keeps a record of them.`}
          confirmLabel="Delete"
          onConfirm={() => experiments.remove(dialog.experiment.experiment_id)}
          onClose={() => setDialog(null)}
          onDone={() => finish(`${dialog.experiment.experiment_title} was deleted.`)}
        />
      )}
    </>
  )
}
