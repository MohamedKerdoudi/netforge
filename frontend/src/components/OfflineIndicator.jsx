export default function OfflineIndicator({ isOnline }) {
  if (isOnline) return null
  return (
    <div className="offline-banner">
      Mode Hors Ligne — Les relevés seront synchronisés automatiquement
    </div>
  )
}
