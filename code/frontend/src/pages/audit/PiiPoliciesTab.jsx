import { Box, TableCell, TableRow } from '@mui/material'
import { piiPolicies } from '../../api/audit'
import TableShell from '../../components/TableShell'
import { formatTimestamp } from './format'
import { usePagedList } from './usePagedList'

const NO_FILTERS = {}

export default function PiiPoliciesTab() {
  const result = usePagedList(piiPolicies.list, NO_FILTERS)

  return (
    <TableShell columns={['Policy', 'Description', 'Handler', 'Match pattern', 'Last changed']} list={result} emptyText="No PII policies yet.">
      {result.items.map((policy) => (
        <TableRow key={policy.policy_id} sx={{ verticalAlign: 'top' }}>
          <TableCell sx={{ fontWeight: 700 }}>{policy.policy_title}</TableCell>
          <TableCell>{policy.policy_description}</TableCell>
          <TableCell sx={{ fontFamily: 'monospace' }}>{policy.function_name}</TableCell>
          <TableCell>
            <Box component="code" sx={{ fontSize: 13, wordBreak: 'break-all' }}>
              {policy.match_pattern}
            </Box>
          </TableCell>
          <TableCell sx={{ whiteSpace: 'nowrap' }}>{formatTimestamp(policy.updated_at ?? policy.created_at)}</TableCell>
        </TableRow>
      ))}
    </TableShell>
  )
}
