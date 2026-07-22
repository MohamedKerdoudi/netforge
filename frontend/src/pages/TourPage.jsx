import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getAssets, getRounds, getReadings, getRoundPrioritize } from '../api/client'
import { getPendingReadings } from '../store/syncStore'
import AssetCard from '../components/AssetCard'

export default function TourPage({ technician }) {
  const navigate = useNavigate()
  const [assets, setAssets] = useState([])
  const [sortedAssets, setSortedAssets] = useState([])
  const [round, setRound] = useState(null)
  const [inspectedMap, setInspectedMap] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadData()
  }, [])

  async function loadData() {
    try {
      const [assetsData, roundsData, readingsData] = await Promise.all([
        getAssets(),
        getRounds(),
        getReadings(),
      ])

      setAssets(assetsData)
      const lastRound = roundsData[0]
      setRound(lastRound)

      const inspected = {}
      const pendingLocal = getPendingReadings()
      for (const r of readingsData) {
        if (r.round_id === lastRound?.id) {
          inspected[r.asset_id] = true
        }
      }
      for (const p of pendingLocal) {
        if (p.round_id === lastRound?.id) {
          inspected[p.asset_id] = true
        }
      }
      setInspectedMap(inspected)

      if (lastRound) {
        try {
          const prioritized = await getRoundPrioritize(lastRound.id)
          const sorted = prioritized
            .filter(p => assetsData.find(a => a.id === p.asset.id))
            .map(p => ({ ...p.asset, priorityScore: p.priority_score }))
          setSortedAssets(sorted)
        } catch {
          setSortedAssets(assetsData)
        }
      } else {
        setSortedAssets(assetsData)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleSelectAsset = (asset) => {
    navigate(`/reading/${asset.id}`)
  }

  const inspectedCount = Object.keys(inspectedMap).length

  if (loading) {
    return <div className="page-center"><div className="spinner" /><p>Chargement de la tournée...</p></div>
  }

  return (
    <div className="tour-page">
      <div className="page-header">
        <h1>Ma Tournée du Jour</h1>
        {round && (
          <div className="round-info">
            <span>Ronde: {round.id}</span>
            <span>Date: {round.date}</span>
            <span>Charge: {round.load}%</span>
            <span>Statut: {round.status}</span>
          </div>
        )}
        <div className="progress-bar-container">
          <div className="progress-bar" style={{ width: `${assets.length ? (inspectedCount / assets.length) * 100 : 0}%` }} />
          <span className="progress-text">{inspectedCount}/{assets.length} machines inspectées</span>
        </div>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="asset-grid">
        {sortedAssets.map((asset) => (
          <AssetCard
            key={asset.id}
            asset={asset}
            priorityScore={asset.priorityScore}
            inspectedCount={inspectedMap[asset.id] ? 1 : 0}
            totalCount={1}
            onSelect={handleSelectAsset}
          />
        ))}
      </div>

      {sortedAssets.length === 0 && (
        <div className="empty-state">
          <p>Aucune machine à inspecter pour cette tournée.</p>
        </div>
      )}
    </div>
  )
}
