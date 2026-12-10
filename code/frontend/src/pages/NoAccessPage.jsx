import { Link } from 'react-router-dom'
import { Button, Typography } from '@mui/material'

export default function NoAccessPage() {
  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom>
        You don&apos;t have access to this page
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        Your role doesn&apos;t have the permission this page needs. If you think you should have access, contact an administrator.
      </Typography>
      <Button component={Link} to="/" variant="contained">
        Go to home page
      </Button>
    </>
  )
}
