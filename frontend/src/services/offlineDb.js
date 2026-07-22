import { openDB } from 'idb'

const DB_NAME = 'hackhire-offline'
const DB_VERSION = 1

let dbPromise = null

function getDb() {
  if (!dbPromise) {
    dbPromise = openDB(DB_NAME, DB_VERSION, {
      upgrade(db) {
        if (!db.objectStoreNames.contains('readings')) {
          db.createObjectStore('readings', { keyPath: 'id', autoIncrement: true })
        }
        if (!db.objectStoreNames.contains('assets')) {
          db.createObjectStore('assets', { keyPath: 'id' })
        }
      },
    })
  }
  return dbPromise
}

export async function storeReadingOffline(reading) {
  const db = await getDb()
  return db.put('readings', { ...reading, synced: false, createdAt: new Date().toISOString() })
}

export async function getPendingOfflineReadings() {
  const db = await getDb()
  return db.getAllFromIndex('readings', 'by_sync', false)
}

export async function markReadingSynced(id) {
  const db = await getDb()
  const reading = await db.get('readings', id)
  if (reading) {
    reading.synced = true
    await db.put('readings', reading)
  }
}

export async function cacheAssets(assets) {
  const db = await getDb()
  const tx = db.transaction('assets', 'readwrite')
  for (const asset of assets) {
    await tx.store.put(asset)
  }
  await tx.done
}

export async function getCachedAssets() {
  const db = await getDb()
  return db.getAll('assets')
}
