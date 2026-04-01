import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import { ProtectedRoute } from './components/ProtectedRoute'
import Navbar from './components/Navbar'

// Pages
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import AddFood from './pages/AddFood'
import AvailableFood from './pages/AvailableFood'
import Notifications from './pages/Notifications'

import './App.css'

function App() {
  return (
    <AuthProvider>
      <div className="app-container">
        
        {/* We moved Navbar into ProtectedRoute for guarded pages, 
            so we only show a generic header on public routes if wanted. 
            But here we just wrap everything cleanly. */}
            
        <Routes>
          {/* Public Routes */}
          <Route path="/" element={
            <>
              <Navbar />
              <main className="main-content">
                <div className="glass-card" style={{ padding: '4rem 2rem', textAlign: 'center', marginTop: '5vh' }}>
                  <div style={{ display: 'inline-block', padding: '1rem', background: 'rgba(255,90,95,0.1)', borderRadius: '50%', marginBottom: '1rem' }}>
                    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--primary)" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/>
                      <path d="m9 12 2 2 4-4"/>
                    </svg>
                  </div>
                  <h1 style={{ color: 'var(--text-main)', fontSize: '2.5rem', marginBottom: '1rem' }}>SmartSurplus</h1>
                  <p style={{ fontSize: '1.2rem', color: 'var(--text-light)', marginBottom: '3rem', maxWidth: '600px', margin: '0 auto 3rem auto' }}>
                    IoT-based food redistribution platform connecting restaurants directly with NGOs. Verified safe algorithms eliminate risks of distributing spoiled food.
                  </p>
                  
                  <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
                    <a href="/login" className="btn btn-primary" style={{ padding: '1rem 2rem', fontSize: '1.1rem' }}>Log In to Platform</a>
                    <a href="/register" className="btn btn-outline" style={{ padding: '1rem 2rem', fontSize: '1.1rem' }}>Join the Network</a>
                  </div>
                </div>
              </main>
              <footer style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-light)', marginTop: 'auto' }}>
                <p>&copy; {new Date().getFullYear()} SmartSurplus. Operating securely and safely.</p>
              </footer>
            </>
          } />
          <Route path="/login" element={
            <>
              <Navbar />
              <main className="main-content"><Login /></main>
            </>
          } />
          <Route path="/register" element={
            <>
              <Navbar />
              <main className="main-content"><Register /></main>
            </>
          } />

          {/* Protected Routes */}
          <Route element={<ProtectedRoute />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/notifications" element={<Notifications />} />
          </Route>
          
          <Route element={<ProtectedRoute allowedRoles={['restaurant']} />}>
            <Route path="/add-food" element={<AddFood />} />
          </Route>
          
          <Route element={<ProtectedRoute allowedRoles={['ngo']} />}>
            <Route path="/available-food" element={<AvailableFood />} />
          </Route>

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </AuthProvider>
  )
}

export default App
