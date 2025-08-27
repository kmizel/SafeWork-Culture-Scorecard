import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useState, useEffect } from 'react'
import ClientDashboard from './components/ClientDashboard'
import AdminDashboard from './components/AdminDashboard'
import Login from './components/Login'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import { DataProvider } from './contexts/DataContext'

function AppContent() {
  const { user, isAdmin } = useAuth()

  if (!user) {
    return <Login />
  }

  return (
    <Router>
      <Routes>
        <Route 
          path="/" 
          element={isAdmin ? <AdminDashboard /> : <ClientDashboard />} 
        />
        <Route 
          path="/admin" 
          element={isAdmin ? <AdminDashboard /> : <Navigate to="/" replace />} 
        />
        <Route 
          path="/client" 
          element={!isAdmin ? <ClientDashboard /> : <Navigate to="/" replace />} 
        />
      </Routes>
    </Router>
  )
}

function App() {
  return (
    <AuthProvider>
      <DataProvider>
        <AppContent />
      </DataProvider>
    </AuthProvider>
  )
}

export default App
