import { Route, Routes } from 'react-router-dom'
import ProtectedRoute from './auth/ProtectedRoute'
import RequirePermission from './auth/RequirePermission'
import AppLayout from './components/AppLayout'
import { SECTIONS } from './navigation'
import LoginPage from './pages/LoginPage'
import MainMenuPage from './pages/MainMenuPage'
import NotFoundPage from './pages/NotFoundPage'
import PlaceholderPage from './pages/PlaceholderPage'
import PermissionsPage from './pages/admin/PermissionsPage'
import RolesPage from './pages/admin/RolesPage'
import UsersPage from './pages/admin/UsersPage'
import AuditLogPage from './pages/audit/AuditLogPage'
import DeliverablesPage from './pages/research/DeliverablesPage'
import ExperimentsPage from './pages/research/ExperimentsPage'
import LiteraturesPage from './pages/research/LiteraturesPage'
import ProjectsPage from './pages/research/ProjectsPage'

const PAGE_COMPONENTS = {
  '/research/projects': ProjectsPage,
  '/research/deliverables': DeliverablesPage,
  '/research/literatures': LiteraturesPage,
  '/research/experiments': ExperimentsPage,
  '/admin/users': UsersPage,
  '/admin/roles': RolesPage,
  '/admin/permissions': PermissionsPage,
  '/audit': AuditLogPage,
}

function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />

      {/* Everything below requires a logged-in user and shares the top bar */}
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>
          <Route index element={<MainMenuPage />} />
          {SECTIONS.flatMap((section) =>
            section.pages.map((page) => {
              const Page = PAGE_COMPONENTS[page.path] ?? PlaceholderPage
              return (
                <Route
                  key={page.path}
                  path={page.path}
                  element={
                    <RequirePermission page={page}>
                      <Page page={page} />
                    </RequirePermission>
                  }
                />
              )
            }),
          )}
          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Route>
    </Routes>
  )
}

export default App
