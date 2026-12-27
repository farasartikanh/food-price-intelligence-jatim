import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from './AuthContext'

export function ProtectedRoute() {
  const { isAuth, loading } = useAuth()
  if (loading) return null
  return isAuth ? <Outlet /> : <Navigate to="/login" replace />
}

export function AdminRoute() {
  const { isAuth, isAdmin, loading } = useAuth()
  if (loading) return null
  if (!isAuth) return <Navigate to="/login" replace />
  if (!isAdmin) return <Navigate to="/dashboard" replace />
  return <Outlet />
}
