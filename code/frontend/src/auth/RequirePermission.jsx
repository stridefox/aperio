import NoAccessPage from '../pages/NoAccessPage'
import { canOpen } from '../navigation'
import { useAuth } from './useAuth'

// This only hides pages. The backend must still check permissions on every request.
export default function RequirePermission({ page, children }) {
  const { user } = useAuth()
  if (!canOpen(user, page)) {
    return <NoAccessPage />
  }
  return children
}
