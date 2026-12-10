import { Box, Chip, Paper, Typography } from '@mui/material'
import { formatChangeData } from './format'

const dataBlock = { fontFamily: 'monospace', fontSize: 13, whiteSpace: 'pre-wrap', wordBreak: 'break-word', m: 0 }

export function ChangeTarget({ change }) {
  return `Research ${change.research_id} · Experiment ${change.experiment_id} · Result ${change.result_id}`
}

export function PiiChips({ entry }) {
  return entry.pii_policies.map((policy) => (
    <Chip
      key={policy.policy_id}
      label={`PII: ${policy.policy_title ?? `policy ${policy.policy_id}`}`}
      size="small"
      color="secondary"
    />
  ))
}

export function ChangeData({ change }) {
  return (
    <Box sx={{ display: 'grid', gridTemplateColumns: { xs: '1fr', sm: '1fr 1fr' }, gap: 2 }}>
      {[
        ['Before', change.old_data],
        ['After', change.updated_data],
      ].map(([label, value]) => (
        <Box key={label}>
          <Typography variant="caption" sx={{ fontWeight: 700 }}>
            {label}
          </Typography>
          <Box component="pre" sx={dataBlock}>
            {formatChangeData(value)}
          </Box>
        </Box>
      ))}
    </Box>
  )
}

export default function DataChangeDetails({ change }) {
  return (
    <Paper variant="outlined" sx={{ p: 2, mb: 2 }}>
      <Box sx={{ display: 'flex', gap: 1, alignItems: 'center', mb: 1, flexWrap: 'wrap' }}>
        <Typography variant="subtitle2">
          <ChangeTarget change={change} />
        </Typography>
        <PiiChips entry={change} />
      </Box>
      <ChangeData change={change} />
    </Paper>
  )
}
