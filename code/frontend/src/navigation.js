import FolderIcon from '@mui/icons-material/Folder'
import MenuBookIcon from '@mui/icons-material/MenuBook'
import ScienceIcon from '@mui/icons-material/Science'
import AssignmentIcon from '@mui/icons-material/Assignment'
import PeopleIcon from '@mui/icons-material/People'
import BadgeIcon from '@mui/icons-material/Badge'
import LockIcon from '@mui/icons-material/Lock'
import HistoryIcon from '@mui/icons-material/History'

// The side menu, the main menu and the routes are all built from this list.
// Each page names the backend permission (Permissions.permission_name) needed to open it.
export const SECTIONS = [
  {
    title: 'Research',
    pages: [
      { path: '/research/projects', permission: 'view_research', title: 'Projects', description: 'Research projects and their teams', icon: FolderIcon },
      { path: '/research/literatures', permission: 'view_research', title: 'Literatures', description: 'Browse and manage research papers', icon: MenuBookIcon },
      { path: '/research/experiments', permission: 'view_research', title: 'Experiments', description: 'Track experiments and their results', icon: ScienceIcon },
      { path: '/research/deliverables', permission: 'view_research', title: 'Deliverables', description: 'Manage research outputs', icon: AssignmentIcon },
    ],
  },
  {
    title: 'Administration',
    pages: [
      { path: '/admin/users', permission: 'view_all_users', title: 'Users', description: 'Manage user accounts', icon: PeopleIcon },
      { path: '/admin/roles', permission: 'view_all_roles', title: 'Roles', description: 'Define roles and the permissions they grant', icon: BadgeIcon },
      { path: '/admin/permissions', permission: 'view_all_permissions', title: 'Permissions', description: 'See what each permission allows', icon: LockIcon },
    ],
  },
  {
    title: 'Audit',
    pages: [
      { path: '/audit', permission: 'view_audit_logs', title: 'Audit Log', description: 'Review system activity', icon: HistoryIcon },
    ],
  },
]

export function canOpen(user, page) {
  return Boolean(user?.permissions?.includes(page.permission))
}

// Only the pages the user can open, and only the sections that still have pages
export function sectionsFor(user) {
  return SECTIONS.map((section) => ({ ...section, pages: section.pages.filter((page) => canOpen(user, page)) })).filter(
    (section) => section.pages.length > 0,
  )
}

export function pagesFor(user) {
  return sectionsFor(user).flatMap((section) => section.pages)
}

// A user with exactly one page skips the main menu and side menu and goes straight to it
export function singlePageFor(user) {
  const pages = pagesFor(user)
  return pages.length === 1 ? pages[0].path : null
}
