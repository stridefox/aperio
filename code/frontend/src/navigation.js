import MenuBookIcon from '@mui/icons-material/MenuBook'
import ScienceIcon from '@mui/icons-material/Science'
import AssignmentIcon from '@mui/icons-material/Assignment'
import PeopleIcon from '@mui/icons-material/People'
import BadgeIcon from '@mui/icons-material/Badge'
import LockIcon from '@mui/icons-material/Lock'
import HistoryIcon from '@mui/icons-material/History'
import { Role } from './auth/roles'

// The side menu, the main menu and the routes are all built from this list
export const SECTIONS = [
  {
    title: 'Research',
    roles: [Role.ADMIN, Role.USER],
    pages: [
      { path: '/research/literatures', title: 'Literatures', description: 'Browse and manage research papers', icon: MenuBookIcon },
      { path: '/research/experiments', title: 'Experiments', description: 'Track experiments and their results', icon: ScienceIcon },
      { path: '/research/deliverables', title: 'Deliverables', description: 'Manage research outputs', icon: AssignmentIcon },
    ],
  },
  {
    title: 'Administration',
    roles: [Role.ADMIN],
    pages: [
      { path: '/admin/users', title: 'Users', description: 'Manage user accounts', icon: PeopleIcon },
      { path: '/admin/roles', title: 'Roles', description: 'Define roles and assignments', icon: BadgeIcon },
      { path: '/admin/permissions', title: 'Permissions', description: 'Control what each role can do', icon: LockIcon },
    ],
  },
  {
    title: 'Audit',
    roles: [Role.AUDITOR],
    pages: [
      { path: '/audit', title: 'Audit Log', description: 'Review system activity', icon: HistoryIcon },
    ],
  },
]

export function sectionsFor(role) {
  return SECTIONS.filter((section) => section.roles.includes(role))
}

export function pagesFor(role) {
  return sectionsFor(role).flatMap((section) => section.pages)
}

// A role with exactly one page skips the main menu and side menu and goes straight to it
export function singlePageFor(role) {
  const pages = pagesFor(role)
  return pages.length === 1 ? pages[0].path : null
}
