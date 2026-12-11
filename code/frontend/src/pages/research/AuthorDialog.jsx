import { useState } from 'react'
import { Alert, Box, Button, Dialog, DialogActions, DialogContent, DialogTitle, MenuItem, TextField } from '@mui/material'
import { authors } from '../../api/research'
import { useSubmit } from '../admin/useSubmit'
import { authorName, PROFESSIONS } from './literature'

// Edits an author's details; the change shows on every work they are attributed to
export default function AuthorDialog({ author, onClose, onDone }) {
  const [form, setForm] = useState({
    author_first: author.first_name ?? '',
    author_last: author.last_name ?? '',
    profession: author.profession ?? '',
    active_since: author.active_since ?? '',
    reference: author.reference ?? '',
  })
  const { submitting, error, submit } = useSubmit(
    () =>
      authors.update(author.author_id, {
        author_first: form.author_first.trim(),
        author_last: form.author_last.trim(),
        profession: form.profession,
        active_since: form.active_since === '' ? null : Number(form.active_since),
        reference: form.reference.trim() || null,
      }),
    onDone,
  )

  const field = (name) => ({
    value: form[name],
    onChange: (event) => setForm({ ...form, [name]: event.target.value }),
    fullWidth: true,
    margin: 'dense',
  })

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <Box component="form" onSubmit={submit}>
        <DialogTitle>Edit {authorName(author)}</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <TextField label="First name" {...field('author_first')} required autoFocus slotProps={{ htmlInput: { maxLength: 64 } }} />
          <TextField label="Last name" {...field('author_last')} required slotProps={{ htmlInput: { maxLength: 64 } }} />
          <TextField label="Profession" {...field('profession')} select required>
            {PROFESSIONS.map((profession) => (
              <MenuItem key={profession} value={profession}>
                {profession}
              </MenuItem>
            ))}
          </TextField>
          <TextField label="Active since (year)" {...field('active_since')} type="number" />
          <TextField label="Reference" {...field('reference')} helperText="A link or other proof of who the author is" />
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Saving…' : 'Save'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}
