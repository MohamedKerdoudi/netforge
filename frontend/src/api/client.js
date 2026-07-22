const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

let authToken = null

export function setToken(token) {
  authToken = token
  if (token) {
    localStorage.setItem('auth_token', token)
  } else {
    localStorage.removeItem('auth_token')
  }
}

export function getToken() {
  if (!authToken) {
    authToken = localStorage.getItem('auth_token')
  }
  return authToken
}

export async function api(path, options = {}) {
  const token = getToken()
  const headers = { 'Content-Type': 'application/json', ...options.headers }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  })

  if (res.status === 401) {
    setToken(null)
    window.location.href = '/login'
    throw new Error('Non autorisé')
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Erreur réseau')
  }

  return res.json()
}

export async function login(matricule, password) {
  const res = await api('/auth/login', {
    method: 'POST',
    body: JSON.stringify({ matricule, password }),
  })
  setToken(res.access_token)
  return res
}

export async function getAssets() {
  return api('/assets')
}

export async function getRounds() {
  return api('/rounds')
}

export async function getRoundPrioritize(roundId) {
  return api(`/rounds/${roundId}/prioritize`)
}

export async function getReadings(params = {}) {
  const qs = new URLSearchParams(params).toString()
  return api(`/readings?${qs}`)
}

export async function createReading(data) {
  return api('/readings', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function getAnomalies(params = {}) {
  const qs = new URLSearchParams(params).toString()
  return api(`/anomalies?${qs}`)
}

export async function syncReadings(readings) {
  return api('/sync', {
    method: 'POST',
    body: JSON.stringify({ readings }),
  })
}
