import { Link } from 'react-router-dom'
import { Button, Typography } from '@mui/material'

export default function NotFoundPage() {
  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom>
        Page not found
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        The page you&apos;re looking for doesn&apos;t exist.
      </Typography>
      <Button component={Link} to="/" variant="contained">
        Back to main menu
      </Button>
    </>
  )
}
