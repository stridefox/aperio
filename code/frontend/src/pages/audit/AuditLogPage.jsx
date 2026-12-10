import { useState } from 'react'
import { Box, Tab, Tabs, Typography } from '@mui/material'
import DataChangesTab from './DataChangesTab'
import PiiPoliciesTab from './PiiPoliciesTab'
import QueryLogTab from './QueryLogTab'

const TABS = [
  { label: 'Queries', Component: QueryLogTab },
  { label: 'Data changes', Component: DataChangesTab },
  { label: 'PII policies', Component: PiiPoliciesTab },
]

export default function AuditLogPage({ page }) {
  const [tab, setTab] = useState(0)
  const Icon = page.icon
  const { Component } = TABS[tab]

  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
        <Icon color="primary" fontSize="large" />
        {page.title}
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        Every query and data change is logged here with personal information redacted.
      </Typography>
      <Box sx={{ borderBottom: 3, mb: 3 }}>
        <Tabs value={tab} onChange={(_, value) => setTab(value)} textColor="inherit" indicatorColor="secondary">
          {TABS.map(({ label }) => (
            <Tab key={label} label={label} />
          ))}
        </Tabs>
      </Box>
      <Component />
    </>
  )
}
