import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from './useAuth'

export default function ProtectedRoute() {
  const { isAuthenticated } = useAuth()
  const location = useLocation()

  if (!isAuthenticated) {
    // Remember where the user was going so login can send them back
    return <Navigate to="/login" replace state={{ from: location }} />
  }
  return <Outlet />
}
