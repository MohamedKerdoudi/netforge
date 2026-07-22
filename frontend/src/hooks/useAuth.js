import { useState, useEffect, useCallback } from 'react'
import { getToken, setToken } from '../api/client'
import { getStoredTechnician, storeTechnician, clearTechnician } from '../store/authStore'

export function useAuth() {
  const [technician, setTechnician] = useState(() => getStoredTechnician())
  const [isAuthenticated, setIsAuthenticated] = useState(() => !!getToken())

  useEffect(() => {
    const token = getToken()
    setIsAuthenticated(!!token)
    if (!token) {
      setTechnician(null)
      clearTechnician()
    }
  }, [])

  const loginSuccess = useCallback((tech, token) => {
    setToken(token)
    storeTechnician(tech)
    setTechnician(tech)
    setIsAuthenticated(true)
  }, [])

  const logout = useCallback(() => {
    setToken(null)
    clearTechnician()
    setTechnician(null)
    setIsAuthenticated(false)
  }, [])

  return { technician, isAuthenticated, loginSuccess, logout }
}
