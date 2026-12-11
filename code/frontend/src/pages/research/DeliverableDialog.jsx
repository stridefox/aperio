import { useState } from 'react'
import { Alert, Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, MenuItem, TextField } from '@mui/material'
import { deliverables } from '../../api/research'
import { useSubmit } from '../admin/useSubmit'
import { changedFields, fromDateInput, toDateInput } from './format'

const STATUSES = ['Not started', 'In-progress', 'Complete', 'Abandoned']

const toForm = (deliverable) => ({
  title: deliverable?.title ?? '',
  deliverable_desc: deliverable?.deliverable_desc ?? '',
  completion_status: deliverable?.completion_status ?? 'Not started',
  started_on: toDateInput(deliverable?.started_on),
  original_due: toDateInput(deliverable?.original_due),
  completion_date: toDateInput(deliverable?.completion_date),
  notes: deliverable?.notes ?? '',
})

const toBody = (form) => ({
  title: form.title.trim(),
  deliverable_desc: form.deliverable_desc.trim() || null,
  completion_status: form.completion_status,
  started_on: fromDateInput(form.started_on),
  original_due: fromDateInput(form.original_due),
  completion_date: fromDateInput(form.completion_date),
  notes: form.notes.trim() || null,
})

// Adds a deliverable to researchId, or edits one when deliverable is given
export default function DeliverableDialog({ researchId, deliverable, onClose, onDone }) {
  const editing = Boolean(deliverable)
  const [form, setForm] = useState(() => toForm(deliverable))
  const { submitting, error, submit } = useSubmit(async () => {
    if (!editing) return deliverables.create({ research_id: researchId, ...toBody(form) })
    const changes = changedFields(toBody(toForm(deliverable)), toBody(form))
    return (await deliverables.update(deliverable.deliverable_id, changes)) ?? deliverable
  }, onDone)

  const field = (name) => ({
    value: form[name],
    onChange: (event) => setForm({ ...form, [name]: event.target.value }),
    fullWidth: true,
    margin: 'dense',
  })
  const dateField = (name) => ({ ...field(name), type: 'date', slotProps: { inputLabel: { shrink: true } } })

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <Box component="form" onSubmit={submit}>
        <DialogTitle>{editing ? `Edit ${deliverable.title}` : 'Add deliverable'}</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <TextField label="Title" {...field('title')} slotProps={{ htmlInput: { maxLength: 64 } }} required autoFocus />
          <TextField label="Description" {...field('deliverable_desc')} multiline minRows={2} />
          <TextField label="Status" {...field('completion_status')} select required>
            {STATUSES.map((status) => (
              <MenuItem key={status} value={status}>
                {status}
              </MenuItem>
            ))}
          </TextField>
          <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', '& > *': { flex: '1 1 160px' } }}>
            <TextField label="Start date" {...dateField('started_on')} helperText={editing ? '' : 'Defaults to today'} />
            <TextField label="Due" {...dateField('original_due')} required />
            <TextField label="Completed" {...dateField('completion_date')} />
          </Box>
          <TextField label="Notes" {...field('notes')} multiline minRows={2} />
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Saving…' : editing ? 'Save' : 'Add deliverable'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}
