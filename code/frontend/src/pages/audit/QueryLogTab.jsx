import { useEffect, useState } from 'react'
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  TableCell,
  TableRow,
  Typography,
} from '@mui/material'
import { getErrorMessage } from '../../api/client'
import { queryLog } from '../../api/audit'
import DataChangeDetails, { PiiChips } from './DataChangeDetails'
import FilterBar from './FilterBar'
import { emptyFilters } from './filters'
import TableShell from '../../components/TableShell'
import { formatTimestamp, formatUser } from './format'
import { usePagedList } from './usePagedList'

const QUERY_TYPES = ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ROLLBACK']

const FILTER_FIELDS = [
  { name: 'query_type', label: 'Query type', options: QUERY_TYPES },
  { name: 'created_by', label: 'User ID', type: 'number' },
  { name: 'start_date', label: 'From', type: 'datetime-local' },
  { name: 'end_date', label: 'To', type: 'datetime-local' },
  { name: 'pii_policy_id', label: 'PII policy ID', type: 'number' },
]

const monospace = { fontFamily: 'monospace', fontSize: 13, whiteSpace: 'pre-wrap', wordBreak: 'break-word' }

function QueryDetailDialog({ queryId, onClose }) {
  const [result, setResult] = useState({ loading: true, error: '', entry: null })

  useEffect(() => {
    let ignore = false
    queryLog
      .get(queryId)
      .then((entry) => {
        if (!ignore) setResult({ loading: false, error: '', entry })
      })
      .catch((error) => {
        if (!ignore) setResult({ loading: false, error: getErrorMessage(error, 'Could not load this entry'), entry: null })
      })
    return () => {
      ignore = true
    }
  }, [queryId])

  const { loading, error, entry } = result

  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="md">
      <DialogTitle>Query #{queryId}</DialogTitle>
      <DialogContent dividers>
        {loading && <CircularProgress />}
        {error && <Alert severity="error">{error}</Alert>}
        {entry && (
          <>
            <Typography variant="body2" color="text.secondary" gutterBottom>
              {formatTimestamp(entry.created_at)} · {formatUser(entry)} · {entry.query_type ?? 'Unknown type'}
            </Typography>
            {entry.pii_policies.length > 0 && (
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 1 }}>
                <PiiChips entry={entry} />
              </Box>
            )}
            <Box component="pre" sx={{ ...monospace, p: 2, bgcolor: 'background.default', border: 2, mb: 3 }}>
              {entry.query_text}
            </Box>
            <Typography variant="h6" component="h3" gutterBottom>
              Data changes
            </Typography>
            {entry.data_changes.length === 0 ? (
              <Typography color="text.secondary">No data changes were recorded for this query.</Typography>
            ) : (
              entry.data_changes.map((change) => (
                <DataChangeDetails key={`${change.research_id}-${change.experiment_id}-${change.result_id}`} change={change} />
              ))
            )}
          </>
        )}
      </DialogContent>
      <DialogActions>
        <Button color="inherit" onClick={onClose}>
          Close
        </Button>
      </DialogActions>
    </Dialog>
  )
}

export default function QueryLogTab() {
  const [filters, setFilters] = useState(() => emptyFilters(FILTER_FIELDS))
  const [openQueryId, setOpenQueryId] = useState(null)
  const list = usePagedList(queryLog.list, filters)

  function applyFilters(next) {
    setFilters(next)
    list.setPage(0)
  }

  return (
    <>
      <FilterBar fields={FILTER_FIELDS} onApply={applyFilters} />
      <TableShell columns={['ID', 'Time', 'User', 'Type', 'Query']} list={list} emptyText="No queries match these filters.">
        {list.items.map((entry) => (
          <TableRow key={entry.query_id} hover onClick={() => setOpenQueryId(entry.query_id)} sx={{ cursor: 'pointer' }}>
            <TableCell>{entry.query_id}</TableCell>
            <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatTimestamp(entry.created_at)}</TableCell>
            <TableCell>{formatUser(entry)}</TableCell>
            <TableCell>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                {entry.query_type && <Chip label={entry.query_type} size="small" />}
                <PiiChips entry={entry} />
              </Box>
            </TableCell>
            <TableCell sx={{ ...monospace, maxWidth: 480 }}>{entry.query_text}</TableCell>
          </TableRow>
        ))}
      </TableShell>
      {openQueryId !== null && <QueryDetailDialog queryId={openQueryId} onClose={() => setOpenQueryId(null)} />}
    </>
  )
}
