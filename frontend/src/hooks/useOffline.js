import { useState, useEffect, useCallback } from 'react'
import { syncPendingReadings } from '../store/syncStore'

export function useOffline() {
  const [isOnline, setIsOnline] = useState(navigator.onLine)
  const [syncing, setSyncing] = useState(false)

  useEffect(() => {
    const goOnline = () => setIsOnline(true)
    const goOffline = () => setIsOnline(false)
    window.addEventListener('online', goOnline)
    window.addEventListener('offline', goOffline)
    return () => {
      window.removeEventListener('online', goOnline)
      window.removeEventListener('offline', goOffline)
    }
  }, [])

  const syncNow = useCallback(async () => {
    if (!navigator.onLine) return
    setSyncing(true)
    try {
      return await syncPendingReadings()
    } finally {
      setSyncing(false)
    }
  }, [])

  useEffect(() => {
    if (isOnline) {
      syncNow()
    }
  }, [isOnline, syncNow])

  return { isOnline, syncing, syncNow }
}
