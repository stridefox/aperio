import { useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  AppBar,
  Box,
  Button,
  Chip,
  Container,
  Drawer,
  IconButton,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  ListSubheader,
  Toolbar,
  Typography,
  useMediaQuery,
} from '@mui/material'
import HomeIcon from '@mui/icons-material/Home'
import LogoutIcon from '@mui/icons-material/Logout'
import MenuIcon from '@mui/icons-material/Menu'
import { useAuth } from '../auth/AuthContext'
import { ROLE_LABELS } from '../auth/roles'
import { sectionsFor } from '../navigation'

const DRAWER_WIDTH = 240

function NavItem({ to, icon: Icon, label, end, onClick }) {
  return (
    <ListItemButton
      component={NavLink}
      to={to}
      end={end}
      onClick={onClick}
      // NavLink marks the current page with .active
      sx={{ '&.active': { bgcolor: 'action.selected' } }}
    >
      <ListItemIcon>
        <Icon />
      </ListItemIcon>
      <ListItemText primary={label} />
    </ListItemButton>
  )
}

/**
 * Shell for every logged-in page: a top bar (app name, user, role, logout)
 * and a side menu listing only the pages the user's role can see.
 */
export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const isDesktop = useMediaQuery((theme) => theme.breakpoints.up('md'))
  const [menuOpen, setMenuOpen] = useState(false)
  const [loggingOut, setLoggingOut] = useState(false)

  const closeMenu = () => setMenuOpen(false)

  async function handleLogout() {
    setLoggingOut(true)
    await logout()
    navigate('/login', { replace: true })
  }

  const navigation = (
    <List component="nav" aria-label="Main navigation">
      <NavItem to="/" end icon={HomeIcon} label="Main menu" onClick={closeMenu} />
      {sectionsFor(user?.role).map((section) => (
        <li key={section.title}>
          <List disablePadding subheader={<ListSubheader>{section.title}</ListSubheader>}>
            {section.pages.map((page) => (
              <NavItem key={page.path} to={page.path} icon={page.icon} label={page.title} onClick={closeMenu} />
            ))}
          </List>
        </li>
      ))}
    </List>
  )

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <AppBar position="fixed" sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
        <Toolbar>
          {!isDesktop && (
            <IconButton color="inherit" edge="start" aria-label="Open menu" onClick={() => setMenuOpen(true)} sx={{ mr: 1 }}>
              <MenuIcon />
            </IconButton>
          )}
          <Typography
            variant="h6"
            component={Link}
            to="/"
            sx={{ flexGrow: 1, color: 'inherit', textDecoration: 'none' }}
          >
            Aperio
          </Typography>
          {user?.username && (
            <Typography variant="body2" sx={{ mr: 1, display: { xs: 'none', sm: 'block' } }}>
              {user.username}
            </Typography>
          )}
          <Chip
            label={ROLE_LABELS[user?.role] ?? 'No role'}
            size="small"
            sx={{ mr: 2, color: 'inherit', borderColor: 'currentColor' }}
            variant="outlined"
          />
          <Button color="inherit" startIcon={<LogoutIcon />} onClick={handleLogout} disabled={loggingOut}>
            Log out
          </Button>
        </Toolbar>
      </AppBar>

      <Drawer
        variant={isDesktop ? 'permanent' : 'temporary'}
        open={isDesktop || menuOpen}
        onClose={closeMenu}
        sx={{
          width: DRAWER_WIDTH,
          flexShrink: 0,
          '& .MuiDrawer-paper': { width: DRAWER_WIDTH, boxSizing: 'border-box' },
        }}
      >
        <Toolbar /> {/* keeps the menu below the top bar */}
        {navigation}
      </Drawer>

      <Box component="main" sx={{ flexGrow: 1, minWidth: 0 }}>
        <Toolbar /> {/* keeps the content below the top bar */}
        <Container sx={{ py: 4 }}>
          <Outlet />
        </Container>
      </Box>
    </Box>
  )
}
