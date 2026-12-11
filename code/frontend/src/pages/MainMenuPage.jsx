import { Link, Navigate } from 'react-router-dom'
import { Alert, Box, Card, CardActionArea, CardContent, Typography } from '@mui/material'
import { useAuth } from '../auth/useAuth'
import { sectionsFor, singlePageFor } from '../navigation'

export default function MainMenuPage() {
  const { user } = useAuth()
  const sections = sectionsFor(user)

  // Users with only one page (e.g. Auditor) skip the main menu entirely
  const singlePage = singlePageFor(user)
  if (singlePage) {
    return <Navigate to={singlePage} replace />
  }

  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom>
        Welcome{user?.username ? `, ${user.username}` : ''}
      </Typography>

      {user?.permissionsFailed ? (
        <Alert severity="error" sx={{ mt: 2 }}>
          Couldn&apos;t load your permissions. Refresh the page to try again.
        </Alert>
      ) : sections.length === 0 ? (
        <Alert severity="info" sx={{ mt: 2 }}>
          Your account doesn&apos;t have access to any pages yet. Contact an administrator.
        </Alert>
      ) : (
        <Typography color="text.secondary" sx={{ mb: 4 }}>
          Choose an area to get started.
        </Typography>
      )}

      {sections.map((section) => (
        <Box component="section" key={section.title} sx={{ mb: 4 }}>
          <Typography variant="h6" component="h2" sx={{ mb: 2 }}>
            {section.title}
          </Typography>
          <Box
            sx={{
              display: 'grid',
              gap: 3,
              gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
            }}
          >
            {section.pages.map(({ path, title, description, icon: Icon }) => (
              <Card key={path} variant="outlined">
                <CardActionArea component={Link} to={path} sx={{ height: '100%' }}>
                  <CardContent>
                    <Icon color="primary" sx={{ fontSize: 40, mb: 1 }} />
                    <Typography variant="h6" component="h3">
                      {title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {description}
                    </Typography>
                  </CardContent>
                </CardActionArea>
              </Card>
            ))}
          </Box>
        </Box>
      ))}
    </>
  )
}
