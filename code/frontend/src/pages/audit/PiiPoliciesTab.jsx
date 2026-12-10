import { useEffect, useState } from 'react'
import { Box, TableCell, TableRow } from '@mui/material'
import { getErrorMessage } from '../../api/client'
import { piiPolicies } from '../../api/audit'
import TableShell from '../../components/TableShell'
import { formatTimestamp } from './format'

export default function PiiPoliciesTab() {
  const [result, setResult] = useState({ loading: true, error: '', items: [] })

  useEffect(() => {
    let ignore = false
    piiPolicies
      .list()
      .then((items) => {
        if (!ignore) setResult({ loading: false, error: '', items })
      })
      .catch((error) => {
        if (!ignore) setResult({ loading: false, error: getErrorMessage(error, 'Could not load PII policies'), items: [] })
      })
    return () => {
      ignore = true
    }
  }, [])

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
