const STORAGE_KEY = 'hackhire_tech'

export function getStoredTechnician() {
  const raw = localStorage.getItem(STORAGE_KEY)
  return raw ? JSON.parse(raw) : null
}

export function storeTechnician(tech) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(tech))
}

export function clearTechnician() {
  localStorage.removeItem(STORAGE_KEY)
}
