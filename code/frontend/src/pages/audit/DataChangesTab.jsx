import { useState } from 'react'
import { Box, TableCell, TableRow } from '@mui/material'
import { dataChanges } from '../../api/audit'
import { ChangeData, ChangeTarget, PiiChips } from './DataChangeDetails'
import FilterBar from './FilterBar'
import { emptyFilters } from './filters'
import TableShell from '../../components/TableShell'
import { formatTimestamp, formatUser } from './format'
import { usePagedList } from './usePagedList'

const FILTER_FIELDS = [
  { name: 'research_id', label: 'Research ID', type: 'number' },
  { name: 'experiment_id', label: 'Experiment ID', type: 'number' },
  { name: 'result_id', label: 'Result ID', type: 'number' },
  { name: 'query_id', label: 'Query ID', type: 'number' },
  { name: 'pii_policy_id', label: 'PII policy ID', type: 'number' },
]

export default function DataChangesTab() {
  const [filters, setFilters] = useState(() => emptyFilters(FILTER_FIELDS))
  const list = usePagedList(dataChanges.list, filters)

  function applyFilters(next) {
    setFilters(next)
    list.setPage(0)
  }

  return (
    <>
      <FilterBar fields={FILTER_FIELDS} onApply={applyFilters} />
      <TableShell columns={['Time', 'User', 'Query', 'Changed row', 'Change']} list={list} emptyText="No data changes match these filters.">
        {list.items.map((change) => (
          <TableRow key={`${change.query_id}-${change.research_id}-${change.experiment_id}-${change.result_id}`} sx={{ verticalAlign: 'top' }}>
            <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatTimestamp(change.created_at)}</TableCell>
            <TableCell>{formatUser(change)}</TableCell>
            <TableCell>
              #{change.query_id} {change.query_type}
            </TableCell>
            <TableCell>
              <Box sx={{ mb: 1 }}>
                <ChangeTarget change={change} />
              </Box>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                <PiiChips entry={change} />
              </Box>
            </TableCell>
            <TableCell sx={{ minWidth: 320 }}>
              <ChangeData change={change} />
            </TableCell>
          </TableRow>
        ))}
      </TableShell>
    </>
  )
}
