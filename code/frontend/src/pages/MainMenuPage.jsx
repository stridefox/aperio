import { Box, Card, CardActionArea, CardContent, Chip, Typography } from '@mui/material'
import ScienceIcon from '@mui/icons-material/Science'
import PeopleIcon from '@mui/icons-material/People'
import BadgeIcon from '@mui/icons-material/Badge'
import LockIcon from '@mui/icons-material/Lock'
import HistoryIcon from '@mui/icons-material/History'
import { useAuth } from '../auth/AuthContext'

// Placeholder menu entries, one per backend feature. Add a `path` to each as its page is built.
const MENU_ITEMS = [
  { title: 'Research', description: 'Browse and manage research', icon: ScienceIcon },
  { title: 'Users', description: 'Manage user accounts', icon: PeopleIcon },
  { title: 'Roles', description: 'Define roles and assignments', icon: BadgeIcon },
  { title: 'Permissions', description: 'Control access to resources', icon: LockIcon },
  { title: 'Audit Log', description: 'Review system activity', icon: HistoryIcon },
]

export default function MainMenuPage() {
  const { user } = useAuth()

  return (
    <>
      <Typography variant="h4" component="h1" gutterBottom>
        Welcome{user?.username ? `, ${user.username}` : ''}
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 4 }}>
        Choose an area to get started.
      </Typography>

      <Box
        sx={{
          display: 'grid',
          gap: 3,
          gridTemplateColumns: 'repeat(auto-fill, minmax(240px, 1fr))',
        }}
      >
        {MENU_ITEMS.map(({ title, description, icon: Icon }) => (
          <Card key={title} variant="outlined">
            <CardActionArea disabled sx={{ height: '100%' }}>
              <CardContent>
                <Icon color="primary" sx={{ fontSize: 40, mb: 1 }} />
                <Typography variant="h6">{title}</Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
                  {description}
                </Typography>
                <Chip label="Coming soon" size="small" />
              </CardContent>
            </CardActionArea>
          </Card>
        ))}
      </Box>
    </>
  )
}
