import { useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  IconButton,
  MenuItem,
  TextField,
  Tooltip,
  Typography,
} from '@mui/material'
import AddIcon from '@mui/icons-material/Add'
import CloseIcon from '@mui/icons-material/Close'
import { literatures } from '../../api/research'
import { useSubmit } from '../admin/useSubmit'
import { authorName, PROFESSIONS } from './literature'

const blankAuthor = () => ({ author_first: '', author_last: '', profession: '' })

const toForm = (work, deliverableId) => ({
  doi: work?.doi ?? '',
  title: work?.title ?? '',
  source: work?.source ?? '',
  deliverable_id: work?.deliverable_id ?? deliverableId ?? '',
})

// Adds a literature entry, or edits one when work is given. Current authors can be removed and new ones added.
export default function LiteratureDialog({ work, deliverableOptions, defaultDeliverableId, onClose, onDone }) {
  const editing = Boolean(work)
  const [form, setForm] = useState(() => toForm(work, defaultDeliverableId))
  const [newAuthors, setNewAuthors] = useState(() => (editing ? [] : [blankAuthor()]))
  const [removedIds, setRemovedIds] = useState([])

  const { submitting, error, submit } = useSubmit(async () => {
    const literature = {
      doi: form.doi.trim(),
      title: form.title.trim(),
      source: form.source.trim() || null,
      deliverable_id: Number(form.deliverable_id),
    }
    const added = newAuthors
      .filter((author) => author.author_first.trim() || author.author_last.trim())
      .map((author) => ({ ...author, author_first: author.author_first.trim(), author_last: author.author_last.trim() }))
    if (!editing) return literatures.create(literature, added)
    let saved = await literatures.update(work.doi, literature, added)
    for (const authorId of removedIds) {
      await literatures.unattribute(saved.doi, authorId)
    }
    if (removedIds.length) saved = await literatures.get(saved.doi)
    return saved
  }, onDone)

  const field = (name) => ({
    value: form[name],
    onChange: (event) => setForm({ ...form, [name]: event.target.value }),
    fullWidth: true,
    margin: 'dense',
  })

  const setAuthor = (index, name, value) =>
    setNewAuthors(newAuthors.map((author, i) => (i === index ? { ...author, [name]: value } : author)))

  const currentAuthors = (work?.authors ?? []).filter((author) => !removedIds.includes(author.author_id))

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="md">
      <Box component="form" onSubmit={submit}>
        <DialogTitle>{editing ? `Edit ${work.title}` : 'Add literature'}</DialogTitle>
        <DialogContent dividers>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <TextField
            label="DOI"
            {...field('doi')}
            required
            autoFocus
            placeholder="10.1038/nature12373"
            helperText="Starts with 10. followed by at least four digits, a slash and the item's suffix"
            slotProps={{ htmlInput: { maxLength: 255 } }}
          />
          <TextField label="Title" {...field('title')} required slotProps={{ htmlInput: { maxLength: 64 } }} />
          <TextField
            label="Source"
            {...field('source')}
            helperText="A URL, or print journal, book or conference paper"
          />
          <TextField label="Deliverable" {...field('deliverable_id')} select required>
            {deliverableOptions.map((deliverable) => (
              <MenuItem key={deliverable.deliverable_id} value={deliverable.deliverable_id}>
                {deliverable.title}
              </MenuItem>
            ))}
          </TextField>

          <Typography variant="subtitle2" sx={{ mt: 2 }}>
            Authors
          </Typography>
          {editing && (
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, my: 1 }}>
              {currentAuthors.length === 0 && (
                <Typography variant="body2" color="text.secondary">
                  No authors are attributed.
                </Typography>
              )}
              {currentAuthors.map((author) => (
                <Chip
                  key={author.author_id}
                  label={authorName(author)}
                  onDelete={() => setRemovedIds([...removedIds, author.author_id])}
                />
              ))}
            </Box>
          )}
          {newAuthors.map((author, index) => (
            <Box key={index} sx={{ display: 'flex', gap: 1, alignItems: 'center', flexWrap: 'wrap', '& > .MuiTextField-root': { flex: '1 1 150px' } }}>
              <TextField
                label="First name"
                size="small"
                margin="dense"
                value={author.author_first}
                onChange={(event) => setAuthor(index, 'author_first', event.target.value)}
                slotProps={{ htmlInput: { maxLength: 64 } }}
              />
              <TextField
                label="Last name"
                size="small"
                margin="dense"
                value={author.author_last}
                onChange={(event) => setAuthor(index, 'author_last', event.target.value)}
                slotProps={{ htmlInput: { maxLength: 64 } }}
              />
              <TextField
                label="Profession"
                size="small"
                margin="dense"
                select
                required={Boolean(author.author_first.trim() || author.author_last.trim())}
                value={author.profession}
                onChange={(event) => setAuthor(index, 'profession', event.target.value)}
              >
                {PROFESSIONS.map((profession) => (
                  <MenuItem key={profession} value={profession}>
                    {profession}
                  </MenuItem>
                ))}
              </TextField>
              <Tooltip title="Remove this row">
                <IconButton aria-label="Remove author row" onClick={() => setNewAuthors(newAuthors.filter((_, i) => i !== index))}>
                  <CloseIcon />
                </IconButton>
              </Tooltip>
            </Box>
          ))}
          <Button size="small" startIcon={<AddIcon />} onClick={() => setNewAuthors([...newAuthors, blankAuthor()])} sx={{ mt: 1 }}>
            Add author
          </Button>
        </DialogContent>
        <DialogActions>
          <Button color="inherit" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={submitting}>
            {submitting ? 'Saving…' : editing ? 'Save' : 'Add literature'}
          </Button>
        </DialogActions>
      </Box>
    </Dialog>
  )
}
