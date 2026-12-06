import { useState } from 'react'
import { Link, NavLink, Outlet, useMatch, useNavigate } from 'react-router-dom'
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
import { pagesFor, sectionsFor } from '../navigation'
import Logo from './Logo'

const DRAWER_WIDTH = 240

function NavItem({ to, icon: Icon, label, end = false, onClick }) {
  const isCurrent = Boolean(useMatch({ path: to, end }))
  return (
    <ListItemButton component={NavLink} to={to} end={end} selected={isCurrent} onClick={onClick}>
      <ListItemIcon>
        <Icon />
      </ListItemIcon>
      <ListItemText primary={label} />
    </ListItemButton>
  )
}

/**
 * Shell for every logged-in page: a top bar (app name, user, role, logout)
 * and, for roles with more than one page, a side menu listing the pages they can see.
 */
export default function AppLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const isDesktop = useMediaQuery((theme) => theme.breakpoints.up('md'))
  const [menuOpen, setMenuOpen] = useState(false)
  const [loggingOut, setLoggingOut] = useState(false)

  // A role with a single page has nowhere else to go, so it gets no side menu
  const showMenu = pagesFor(user?.role).length > 1
  const closeMenu = () => setMenuOpen(false)

  async function handleLogout() {
    setLoggingOut(true)
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <AppBar position="fixed" sx={{ zIndex: (theme) => theme.zIndex.drawer + 1 }}>
        <Toolbar>
          {showMenu && !isDesktop && (
            <IconButton color="inherit" edge="start" aria-label="Open menu" onClick={() => setMenuOpen(true)} sx={{ mr: 1 }}>
              <MenuIcon />
            </IconButton>
          )}
          <Typography
            variant="h6"
            component={Link}
            to="/"
            sx={{ flexGrow: 1, color: 'inherit', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: 1.25 }}
          >
            <Logo size={34} />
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
            variant="outlined"
            sx={{ mr: 1, color: 'inherit', borderColor: 'currentColor' }}
          />
          <Button color="inherit" startIcon={<LogoutIcon />} onClick={handleLogout} disabled={loggingOut} sx={{ ml: 1 }}>
            Log out
          </Button>
        </Toolbar>
      </AppBar>

      {showMenu && (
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
        </Drawer>
      )}

      <Box component="main" sx={{ flexGrow: 1, minWidth: 0 }}>
        <Toolbar /> {/* keeps the content below the top bar */}
        <Container sx={{ py: 4 }}>
          <Outlet />
        </Container>
      </Box>
    </Box>
  )
}
