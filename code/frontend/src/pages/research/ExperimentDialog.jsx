import { useState } from 'react'
import { Alert, Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, MenuItem, TextField } from '@mui/material'
import { experiments } from '../../api/research'
import { useSubmit } from '../admin/useSubmit'

// Adds an experiment to researchId, or edits one when experiment is given. An experiment stays in its project.
export default function ExperimentDialog({ researchId, experiment, deliverableOptions, defaultDeliverableId, onClose, onDone }) {
  const editing = Boolean(experiment)
  const [form, setForm] = useState(() => ({
    experiment_title: experiment?.experiment_title ?? '',
    deliverable_id: experiment?.deliverable_id ?? defaultDeliverableId ?? '',
    experiment_desc: experiment?.experiment_desc ?? '',
    experiment_method: experiment?.experiment_method ?? '',
  }))
  const { submitting, error, submit } = useSubmit(() => {
    const body = {
      research_id: researchId,
      deliverable_id: Number(form.deliverable_id),
      experiment_title: form.experiment_title.trim(),
      experiment_desc: form.experiment_desc.trim() || null,
      experiment_method: form.experiment_method.trim() || null,
    }
    return editing ? experiments.update(experiment.experiment_id, body) : experiments.create(body)
  }, onDone)

  const field = (name) => ({
    value: form[name],
    onChange: (event) => setForm({ ...form, [name]: event.target.value }),
    fullWidth: true,
    margin: 'dense',
  })

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <Box component="form" onSubmit={submit}>
        <DialogTitle>{editing ? `Edit ${experiment.experiment_title}` : 'Add experiment'}</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <TextField label="Title" {...field('experiment_title')} required autoFocus slotProps={{ htmlInput: { maxLength: 45 } }} />
          <TextField label="Deliverable" {...field('deliverable_id')} select required>
            {deliverableOptions.map((deliverable) => (
              <MenuItem key={deliverable.deliverable_id} value={deliverable.deliverable_id}>
                {deliverable.title}
              </MenuItem>
            ))}
          </TextField>
          <TextField label="Description" {...field('experiment_desc')} multiline minRows={2} />
          <TextField label="Method" {...field('experiment_method')} multiline minRows={2} />
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Saving…' : editing ? 'Save' : 'Add experiment'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}
