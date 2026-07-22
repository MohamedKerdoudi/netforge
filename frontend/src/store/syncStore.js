import { getReadings, createReading } from '../api/client'

export const SYNC_KEY = 'hackhire_pending_readings'

export function getPendingReadings() {
  try {
    const raw = localStorage.getItem(SYNC_KEY)
    return raw ? JSON.parse(raw) : []
  } catch {
    return []
  }
}

export function addPendingReading(reading) {
  const pending = getPendingReadings()
  pending.push({ ...reading, _pendingId: Date.now().toString(36) + Math.random().toString(36).slice(2) })
  localStorage.setItem(SYNC_KEY, JSON.stringify(pending))
}

export function removePendingReading(pendingId) {
  const pending = getPendingReadings().filter(r => r._pendingId !== pendingId)
  localStorage.setItem(SYNC_KEY, JSON.stringify(pending))
}

export async function syncPendingReadings() {
  const pending = getPendingReadings()
  if (pending.length === 0) return { synced: 0, failed: 0 }

  let synced = 0
  let failed = 0

  for (const reading of pending) {
    try {
      const result = await createReading({
        asset_id: reading.asset_id,
        round_id: reading.round_id,
        type: reading.type,
        value: reading.value,
        value_text: reading.value_text,
        unit: reading.unit,
        timestamp: reading.timestamp,
        load: reading.load,
      })
      if (!result.error) {
        removePendingReading(reading._pendingId)
        synced++
      } else {
        failed++
      }
    } catch {
      failed++
    }
  }

  return { synced, failed }
}
