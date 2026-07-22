import { useState, useEffect } from 'react'
import { useOffline } from '../hooks/useOffline'
import { getPendingReadings } from '../store/syncStore'

export default function SyncIndicator() {
  const { isOnline, syncing, syncNow } = useOffline()
  const [pendingCount, setPendingCount] = useState(0)

  useEffect(() => {
    const check = () => setPendingCount(getPendingReadings().length)
    check()
    const interval = setInterval(check, 3000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    if (isOnline && pendingCount > 0 && !syncing) {
      syncNow().then(() => setPendingCount(getPendingReadings().length))
    }
  }, [isOnline, pendingCount, syncing, syncNow])

  return (
    <div className={`sync-indicator ${isOnline ? 'online' : 'offline'}`}>
      {!isOnline && (
        <span className="sync-badge offline-badge">HORS LIGNE — {pendingCount} en attente</span>
      )}
      {syncing && (
        <span className="sync-badge syncing-badge">Synchronisation...</span>
      )}
      {isOnline && pendingCount > 0 && (
        <span className="sync-badge pending-badge">{pendingCount} relevés à synchroniser</span>
      )}
    </div>
  )
}
