import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './hooks/useAuth'
import ProtectedRoute from './components/ProtectedRoute'
import NavBar from './components/NavBar'
import SyncIndicator from './components/SyncIndicator'
import Login from './pages/Login'
import TourPage from './pages/TourPage'
import ReadingForm from './pages/ReadingForm'
import AnomaliesPage from './pages/AnomaliesPage'

export default function App() {
  const { technician, isAuthenticated, loginSuccess, logout } = useAuth()

  return (
    <div className="app">
      {isAuthenticated && <NavBar technician={technician} onLogout={logout} />}
      {isAuthenticated && <SyncIndicator />}
      <main className="main-content">
        <Routes>
          <Route path="/login" element={
            isAuthenticated ? <Navigate to="/" replace /> : <Login onLogin={loginSuccess} />
          } />
          <Route path="/" element={
            <ProtectedRoute isAuthenticated={isAuthenticated}>
              <TourPage technician={technician} />
            </ProtectedRoute>
          } />
          <Route path="/reading/:assetId" element={
            <ProtectedRoute isAuthenticated={isAuthenticated}>
              <ReadingForm technician={technician} />
            </ProtectedRoute>
          } />
          <Route path="/anomalies" element={
            <ProtectedRoute isAuthenticated={isAuthenticated}>
              <AnomaliesPage />
            </ProtectedRoute>
          } />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  )
}
