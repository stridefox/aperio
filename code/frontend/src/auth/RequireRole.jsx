import NoAccessPage from '../pages/NoAccessPage'
import { useAuth } from './useAuth'

// This only hides pages. The backend must still check permissions on every request.
export default function RequireRole({ roles, children }) {
  const { user } = useAuth()
  if (!roles.includes(user?.role)) {
    return <NoAccessPage />
  }
  return children
}
