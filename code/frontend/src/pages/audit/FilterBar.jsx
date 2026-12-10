import { useState } from 'react'
import { Box, Button, MenuItem, TextField } from '@mui/material'
import { emptyFilters } from './filters'

// Filters apply only on "Apply", so typing doesn't send a request per keystroke
export default function FilterBar({ fields, onApply }) {
  const [draft, setDraft] = useState(() => emptyFilters(fields))

  function handleSubmit(event) {
    event.preventDefault()
    onApply(draft)
  }

  function handleClear() {
    const cleared = emptyFilters(fields)
    setDraft(cleared)
    onApply(cleared)
  }

  return (
    <Box component="form" onSubmit={handleSubmit} sx={{ display: 'flex', flexWrap: 'wrap', gap: 2, alignItems: 'center', mb: 3 }}>
      {fields.map(({ name, label, type = 'text', options }) => (
        <TextField
          key={name}
          label={label}
          size="small"
          type={options ? undefined : type}
          select={Boolean(options)}
          value={draft[name]}
          onChange={(event) => setDraft({ ...draft, [name]: event.target.value })}
          slotProps={{ inputLabel: type === 'datetime-local' ? { shrink: true } : undefined, htmlInput: type === 'number' ? { min: 1 } : undefined }}
          sx={{ minWidth: options || type === 'datetime-local' ? 200 : 140 }}
        >
          {options && [
            <MenuItem key="" value="">
              Any
            </MenuItem>,
            ...options.map((option) => (
              <MenuItem key={option} value={option}>
                {option}
              </MenuItem>
            )),
          ]}
        </TextField>
      ))}
      <Button type="submit" variant="contained">
        Apply
      </Button>
      <Button color="inherit" onClick={handleClear}>
        Clear
      </Button>
    </Box>
  )
}
