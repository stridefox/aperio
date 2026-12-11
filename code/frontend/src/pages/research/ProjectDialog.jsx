import { useState } from 'react'
import { Alert, Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, FormControlLabel, Switch, TextField } from '@mui/material'
import { projects } from '../../api/research'
import { useSubmit } from '../admin/useSubmit'
import { changedFields, fromDateInput, toDateInput } from './format'

const toForm = (project) => ({
  project_title: project?.project_title ?? '',
  description: project?.description ?? '',
  started_on: toDateInput(project?.started_on),
  expected_end_time: toDateInput(project?.expected_end_time),
  actual_end_time: toDateInput(project?.actual_end_time),
  is_tentative: Boolean(project?.is_tentative),
})

const toBody = (form) => ({
  project_title: form.project_title.trim(),
  description: form.description.trim() || null,
  started_on: fromDateInput(form.started_on),
  expected_end_time: fromDateInput(form.expected_end_time),
  actual_end_time: fromDateInput(form.actual_end_time),
  is_tentative: form.is_tentative,
})

// Adds a project, or edits one when project is given
export default function ProjectDialog({ project, onClose, onDone }) {
  const editing = Boolean(project)
  const [form, setForm] = useState(() => toForm(project))
  const { submitting, error, submit } = useSubmit(async () => {
    if (!editing) return projects.create(toBody(form))
    const changes = changedFields(toBody(toForm(project)), toBody(form))
    return (await projects.update(project.research_id, changes)) ?? project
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
        <DialogTitle>{editing ? `Edit ${project.project_title}` : 'Add project'}</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <TextField label="Title" {...field('project_title')} slotProps={{ htmlInput: { maxLength: 50 } }} required autoFocus />
          <TextField label="Description" {...field('description')} multiline minRows={2} />
          <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', '& > *': { flex: '1 1 160px' } }}>
            <TextField label="Start date" {...dateField('started_on')} helperText={editing ? '' : 'Defaults to today'} />
            <TextField label="Expected end" {...dateField('expected_end_time')} required />
            <TextField label="Actual end" {...dateField('actual_end_time')} />
          </Box>
          <FormControlLabel
            control={<Switch checked={form.is_tentative} onChange={(event) => setForm({ ...form, is_tentative: event.target.checked })} />}
            label="Tentative (not fully confirmed yet)"
            sx={{ mt: 1 }}
          />
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Saving…' : editing ? 'Save' : 'Add project'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}
