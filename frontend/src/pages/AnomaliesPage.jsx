import { useState, useEffect } from 'react'
import { getAnomalies, getAssets } from '../api/client'

const SEVERITY_COLORS = {
  block: '#dc2626',
  warn: '#f59e0b',
}

export default function AnomaliesPage() {
  const [anomalies, setAnomalies] = useState([])
  const [assets, setAssets] = useState([])
  const [filterSeverity, setFilterSeverity] = useState('')
  const [filterAsset, setFilterAsset] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  async function loadData() {
    try {
      const [anomaliesData, assetsData] = await Promise.all([
        getAnomalies(),
        getAssets(),
      ])
      setAnomalies(anomaliesData)
      setAssets(assetsData)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const getAssetName = (id) => {
    const asset = assets.find(a => a.id === id)
    return asset ? `${asset.tag} (${asset.type})` : id
  }

  const filtered = anomalies.filter(a => {
    if (filterSeverity && a.severity !== filterSeverity) return false
    if (filterAsset && a.asset_id !== filterAsset) return false
    return true
  })

  const uniqueAssets = [...new Set(anomalies.map(a => a.asset_id))]

  if (loading) {
    return <div className="page-center"><div className="spinner" /><p>Chargement des anomalies...</p></div>
  }

  return (
    <div className="anomalies-page">
      <div className="page-header">
        <h1>Anomalies ({anomalies.length})</h1>
        <p className="page-subtitle">Détection par seuils, charge usine et dérive lente</p>
      </div>

      <div className="filters">
        <select value={filterSeverity} onChange={e => setFilterSeverity(e.target.value)}>
          <option value="">Toutes sévérités</option>
          <option value="block">Blocante</option>
          <option value="warn">Avertissement</option>
        </select>
        <select value={filterAsset} onChange={e => setFilterAsset(e.target.value)}>
          <option value="">Toutes machines</option>
          {uniqueAssets.map(aid => (
            <option key={aid} value={aid}>{getAssetName(aid)}</option>
          ))}
        </select>
      </div>

      <div className="anomaly-list">
        {filtered.length === 0 ? (
          <div className="empty-state">
            <p>Aucune anomalie trouvée</p>
          </div>
        ) : (
          filtered.map(a => (
            <div key={a.id} className={`anomaly-card ${a.severity}`}>
              <div className="anomaly-header">
                <span className="anomaly-severity" style={{ backgroundColor: SEVERITY_COLORS[a.severity] }}>
                  {a.severity === 'block' ? 'BLOCANT' : 'ATTENTION'}
                </span>
                <span className="anomaly-id">{a.id}</span>
              </div>
              <div className="anomaly-body">
                <p className="anomaly-message">{a.message}</p>
                <div className="anomaly-meta">
                  <span>Machine: {getAssetName(a.asset_id)}</span>
                  <span>Type: {a.type}</span>
                  <span>Règle: {a.rule}</span>
                  <span>Date: {new Date(a.timestamp).toLocaleDateString()}</span>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
