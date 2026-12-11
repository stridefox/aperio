import { useCallback, useState } from 'react'
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  IconButton,
  TableCell,
  TableRow,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import CheckIcon from '@mui/icons-material/Check'
import CloseIcon from '@mui/icons-material/Close'
import DeleteIcon from '@mui/icons-material/Delete'
import EditIcon from '@mui/icons-material/Edit'
import { getErrorMessage } from '../../api/client'
import { experiments } from '../../api/research'
import TableShell from '../../components/TableShell'
import { useAllItems } from '../admin/useAllItems'
import { METRICS } from './experiment'

const COLUMNS = ['Value', 'Metric', 'Description', '']
const blankResult = { result_value: '', metric: null, result_desc: '' }

const toBody = (form) => ({
  result_value: form.result_value === '' ? null : Number(form.result_value),
  metric: form.metric,
  result_desc: form.result_desc.trim() || null,
})

const formatValue = (value) => (value == null ? '—' : Number(value).toLocaleString())

function MetricPicker({ value, onChange, required, sx }) {
  return (
    <Autocomplete
      options={METRICS}
      value={value}
      onChange={(_, next) => onChange(next)}
      size="small"
      sx={sx}
      renderInput={(params) => <TextField {...params} label="Metric" required={required} />}
    />
  )
}

// An experiment's results, with inline editing and a row for adding one
export default function ResultsDialog({ experiment, canManage, onClose, onChanged }) {
  const [reloadCount, setReloadCount] = useState(0)
  const [adding, setAdding] = useState(blankResult)
  const [editing, setEditing] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const experimentId = experiment.experiment_id

  const loadResults = useCallback(() => experiments.listResults(experimentId), [experimentId])
  const list = useAllItems(loadResults, reloadCount, 'Could not load results')

  async function run(action, message) {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await action()
      setNotice(message)
      setReloadCount((count) => count + 1)
      onChanged()
      return true
    } catch (caught) {
      setError(getErrorMessage(caught))
      return false
    } finally {
      setBusy(false)
    }
  }

  async function addResult(event) {
    event.preventDefault()
    if (await run(() => experiments.addResult(experimentId, toBody(adding)), 'The result was added.')) setAdding(blankResult)
  }

  async function saveEdit() {
    if (await run(() => experiments.updateResult(editing.result_id, toBody(editing)), 'The result was updated.')) setEditing(null)
  }

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="lg">
      <DialogTitle>{experiment.experiment_title}: results</DialogTitle>
      <DialogContent dividers>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError('')}>
            {error}
          </Alert>
        )}
        {notice && (
          <Alert severity="success" sx={{ mb: 2 }} onClose={() => setNotice('')}>
            {notice}
          </Alert>
        )}

        <TableShell columns={COLUMNS} list={list} emptyText="No results are recorded yet.">
          {list.items.map((result) =>
            editing?.result_id === result.result_id ? (
              <TableRow key={result.result_id}>
                <TableCell>
                  <TextField size="small" type="number" label="Value" value={editing.result_value} onChange={(event) => setEditing({ ...editing, result_value: event.target.value })} sx={{ width: 130 }} />
                </TableCell>
                <TableCell>
                  <MetricPicker value={editing.metric} onChange={(value) => setEditing({ ...editing, metric: value })} required sx={{ minWidth: 160 }} />
                </TableCell>
                <TableCell>
                  <TextField size="small" fullWidth label="Description" value={editing.result_desc} onChange={(event) => setEditing({ ...editing, result_desc: event.target.value })} />
                </TableCell>
                <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                  <Tooltip title="Save">
                    <span>
                      <IconButton aria-label="Save result" disabled={busy || !editing.metric} onClick={saveEdit}>
                        <CheckIcon />
                      </IconButton>
                    </span>
                  </Tooltip>
                  <Tooltip title="Cancel">
                    <IconButton aria-label="Cancel editing" onClick={() => setEditing(null)}>
                      <CloseIcon />
                    </IconButton>
                  </Tooltip>
                </TableCell>
              </TableRow>
            ) : (
              <TableRow key={result.result_id}>
                <TableCell>{formatValue(result.result_value)}</TableCell>
                <TableCell>{result.metric}</TableCell>
                <TableCell>{result.result_desc ?? '—'}</TableCell>
                <TableCell align="right" sx={{ whiteSpace: 'nowrap' }}>
                  {canManage && (
                    <>
                      <Tooltip title="Edit">
                        <IconButton
                          aria-label={`Edit result ${result.result_id}`}
                          onClick={() =>
                            setEditing({ ...result, result_value: result.result_value ?? '', result_desc: result.result_desc ?? '' })
                          }
                        >
                          <EditIcon />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="Delete">
                        <span>
                          <IconButton
                            aria-label={`Delete result ${result.result_id}`}
                            disabled={busy}
                            onClick={() => run(() => experiments.removeResult(result.result_id), 'The result was deleted.')}
                          >
                            <DeleteIcon />
                          </IconButton>
                        </span>
                      </Tooltip>
                    </>
                  )}
                </TableCell>
              </TableRow>
            ),
          )}
        </TableShell>

        {canManage && (
          <>
            <Typography variant="subtitle2" sx={{ mt: 3, mb: 1 }}>
              Add a result
            </Typography>
            <Box component="form" onSubmit={addResult} sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, alignItems: 'center' }}>
              <TextField label="Value" size="small" type="number" value={adding.result_value} onChange={(event) => setAdding({ ...adding, result_value: event.target.value })} sx={{ width: 130 }} />
              <MetricPicker value={adding.metric} onChange={(value) => setAdding({ ...adding, metric: value })} required sx={{ minWidth: 180 }} />
              <TextField label="Description" size="small" value={adding.result_desc} onChange={(event) => setAdding({ ...adding, result_desc: event.target.value })} sx={{ flex: '1 1 220px' }} />
              <Button type="submit" variant="contained" startIcon={<AddIcon />} disabled={busy || !adding.metric}>
                Add result
              </Button>
            </Box>
          </>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  )
}
