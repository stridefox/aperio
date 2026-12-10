import { Route, Routes } from 'react-router-dom'
import ProtectedRoute from './auth/ProtectedRoute'
import RequireRole from './auth/RequireRole'
import AppLayout from './components/AppLayout'
import { SECTIONS } from './navigation'
import LoginPage from './pages/LoginPage'
import MainMenuPage from './pages/MainMenuPage'
import NotFoundPage from './pages/NotFoundPage'
import PlaceholderPage from './pages/PlaceholderPage'
import UsersPage from './pages/admin/UsersPage'
import AuditLogPage from './pages/audit/AuditLogPage'

const PAGE_COMPONENTS = {
  '/admin/users': UsersPage,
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
                    <RequireRole roles={section.roles}>
                      <Page page={page} />
                    </RequireRole>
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
