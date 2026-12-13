import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './auth/AuthContext'
import { ThemeProvider } from './context/ThemeContext'
import { ProtectedRoute, AdminRoute } from './auth/ProtectedRoute'
import MainLayout from './layouts/MainLayout'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import BIDashboardPage from './pages/BIDashboardPage'
import HistoricalPage from './pages/HistoricalPage'
import ComparisonPage from './pages/ComparisonPage'
import PredictionPage from './pages/PredictionPage'
import EarlyWarningPage from './pages/EarlyWarningPage'
import AdminUsersPage from './pages/admin/AdminUsersPage'
import AdminSettingsPage from './pages/admin/AdminSettingsPage'

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            {/* Publik */}
            <Route path="/login" element={<LoginPage />} />
            <Route path="/" element={<Navigate to="/dashboard" replace />} />

            {/* Terproteksi — Semua Pengguna yang Login */}
            <Route element={<ProtectedRoute />}>
              <Route element={<MainLayout />}>
                <Route path="/dashboard" element={<DashboardPage />} />
                <Route path="/bi" element={<BIDashboardPage />} />
                <Route path="/historis" element={<HistoricalPage />} />
                <Route path="/perbandingan" element={<ComparisonPage />} />
                <Route path="/prediksi" element={<PredictionPage />} />
                <Route path="/early-warning" element={<EarlyWarningPage />} />

                {/* Admin Only — Khusus Pemerintah Daerah */}
                <Route element={<AdminRoute />}>
                  <Route path="/admin/pengguna" element={<AdminUsersPage />} />
                  <Route path="/admin/pengaturan" element={<AdminSettingsPage />} />
                </Route>
              </Route>
            </Route>

            {/* Catch-all */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}
