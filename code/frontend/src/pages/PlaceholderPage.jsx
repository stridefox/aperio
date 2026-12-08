import { Chip, Paper, Typography } from '@mui/material'

/** Stand-in for a feature page that hasn't been built yet. */
export default function PlaceholderPage({ page }) {
  const Icon = page.icon
  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
        <Icon color="primary" fontSize="large" />
        {page.title}
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 4 }}>
        {page.description}
      </Typography>
      <Paper variant="outlined" sx={{ p: 6, textAlign: 'center', borderStyle: 'dashed' }}>
        <Chip label="Coming soon" sx={{ mb: 1.5 }} />
        <Typography color="text.secondary">This page hasn&apos;t been built yet.</Typography>
      </Paper>
    </>
  )
}
