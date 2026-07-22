import { useState, useEffect, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getAssets, getReadings, createReading, getRounds } from '../api/client'
import { addPendingReading } from '../store/syncStore'

const MEASURE_TYPES = ['temperature', 'vibration', 'visual']

const UNIT_MAP = {
  temperature: '°C',
  vibration: 'mm/s',
  visual: '',
}

const VISUAL_OPTIONS = ['ok', 'defect', 'leak', 'noise', 'damage']

export default function ReadingForm() {
  const { assetId } = useParams()
  const navigate = useNavigate()
  const [asset, setAsset] = useState(null)
  const [roundId, setRoundId] = useState(null)
  const [type, setType] = useState('temperature')
  const [value, setValue] = useState('')
  const [visualValue, setVisualValue] = useState('ok')
  const [feedback, setFeedback] = useState(null)
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [recentReadings, setRecentReadings] = useState([])
  const [isOnline, setIsOnline] = useState(navigator.onLine)
  const [savedCount, setSavedCount] = useState(0)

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

  useEffect(() => {
    loadData()
  }, [assetId])

  async function loadData() {
    try {
      const [assetsData, readingsData, roundsData] = await Promise.all([
        getAssets(),
        getReadings({ asset_id: assetId, limit: 10 }),
        getRounds().catch(() => []),
      ])
      const found = assetsData.find(a => a.id === assetId)
      setAsset(found)
      setRecentReadings(readingsData || [])
      if (roundsData && roundsData.length > 0) {
        setRoundId(roundsData[0].id)
      }
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const threshold = asset && asset.thresholds ? asset.thresholds[type] || {} : {}

  function checkAnomaly(type, val) {
    if (!asset || !threshold) return null
    const numVal = parseFloat(val)

    if (type === 'visual') {
      const expected = threshold.expected || 'ok'
      if (val.toLowerCase() !== expected) {
        return { severity: 'block', message: `Inspection visuelle anormale: "${val}" ≠ "${expected}" attendu` }
      }
      return null
    }

    if (isNaN(numVal)) return null

    if (threshold.max && numVal > threshold.max) {
      return { severity: 'block', message: `Valeur ${numVal}${UNIT_MAP[type]} DÉPASSE le seuil max ${threshold.max}${UNIT_MAP[type]} !` }
    }
    if (threshold.max && numVal > threshold.max * 0.85) {
      return { severity: 'warn', message: `Attention: ${numVal}${UNIT_MAP[type]} proche du seuil max ${threshold.max}${UNIT_MAP[type]}` }
    }
    if (threshold.min && numVal < threshold.min) {
      return { severity: 'warn', message: `Valeur ${numVal}${UNIT_MAP[type]} inférieure au seuil min ${threshold.min}${UNIT_MAP[type]}` }
    }
    return null
  }

  function getThresholdHint() {
    if (!threshold) return ''
    if (type === 'visual') return `Attendu: ${threshold.expected || 'ok'}`
    return `Plage normale: [${threshold.min ?? '-'} — ${threshold.max ?? '-'}] ${threshold.unit || ''}`
  }

  const handleTypeChange = useCallback((newType) => {
    setType(newType)
    setValue('')
    setFeedback(null)
  }, [])

  const handleValueChange = useCallback((val) => {
    setValue(val)
    if (val === '') {
      setFeedback(null)
      return
    }
    setFeedback(checkAnomaly(type, val))
  }, [type, asset])

  const handleVisualChange = useCallback((val) => {
    setVisualValue(val)
    setFeedback(checkAnomaly(type, val))
  }, [type, asset])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitting(true)

    const floatVal = type !== 'visual' ? parseFloat(value) : null
    const textVal = type === 'visual' ? visualValue : null
    const unit = UNIT_MAP[type]

    const readingData = {
      asset_id: assetId,
      round_id: roundId || `OFFLINE-${Date.now()}`,
      type,
      value: !isNaN(floatVal) ? floatVal : null,
      value_text: textVal,
      unit,
      timestamp: new Date().toISOString(),
      load: null,
    }

    try {
      if (navigator.onLine) {
        const result = await createReading(readingData)
        setFeedback({ severity: 'success', message: 'Relevé enregistré avec succès' })
        if (result.anomaly) {
          setFeedback({ severity: result.severity || 'warn', message: result.anomaly })
        }
      } else {
        addPendingReading(readingData)
        setFeedback({ severity: 'success', message: 'Relevé sauvegardé localement (synchro au retour réseau)' })
      }
      setSavedCount(c => c + 1)
      setValue('')
    } catch (err) {
      addPendingReading(readingData)
      setFeedback({ severity: 'success', message: 'Relevé sauvegardé localement' })
      setSavedCount(c => c + 1)
      setValue('')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return <div className="page-center"><div className="spinner" /><p>Chargement...</p></div>
  }

  if (!asset) {
    return (
      <div className="page-center">
        <p>Machine non trouvée</p>
        <button className="btn-primary" onClick={() => navigate('/')}>Retour à la tournée</button>
      </div>
    )
  }

  const unit = UNIT_MAP[type]

  return (
    <div className="reading-page">
      <div className="page-header">
        <button className="btn-back" onClick={() => navigate('/')}>← Retour à la tournée</button>
        <h1>{asset.tag}</h1>
        <div className="asset-meta-row">
          <span className="asset-type-label">{asset.type}</span>
          <span className="asset-location">{asset.location}</span>
          <span className={`criticality-badge ${asset.criticality}`}>{asset.criticality}</span>
        </div>
        {!isOnline && <div className="offline-banner">Mode Hors Ligne — Les relevés seront synchronisés automatiquement</div>}
        {savedCount > 0 && <div className="saved-count-banner">{savedCount} relevé(s) enregistré(s) pour cette machine</div>}
      </div>

      <div className="recent-readings">
        <h3>Derniers relevés</h3>
        {recentReadings.length === 0 ? (
          <p className="no-data">Aucun relevé récent</p>
        ) : (
          <div className="mini-table">
            {recentReadings.slice(0, 5).map(r => (
              <div key={r.id} className="mini-row">
                <span className="mini-date">{new Date(r.timestamp).toLocaleDateString()}</span>
                <span className="mini-type">{r.type}</span>
                <span className="mini-value">{r.value !== null ? `${r.value}${r.unit || ''}` : r.value_text || '—'}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="reading-form">
        <div className="form-group">
          <label>Type de mesure</label>
          <div className="type-selector">
            {MEASURE_TYPES.map(t => (
              <button
                key={t}
                type="button"
                className={`type-btn ${type === t ? 'active' : ''}`}
                onClick={() => handleTypeChange(t)}
              >
                <span className="type-icon">
                  {t === 'temperature' ? '🌡' : t === 'vibration' ? '📳' : '👁'}
                </span>
                <span className="type-label">
                  {t === 'temperature' ? 'Température' : t === 'vibration' ? 'Vibration' : 'Visuel'}
                </span>
              </button>
            ))}
          </div>
          <small className="threshold-hint">{getThresholdHint()}</small>
        </div>

        {type === 'visual' ? (
          <div className="form-group">
            <label>Résultat visuel</label>
            <div className="visual-selector">
              {VISUAL_OPTIONS.map(v => (
                <button
                  key={v}
                  type="button"
                  className={`vis-btn ${visualValue === v ? 'active' : ''} ${v !== 'ok' ? 'vis-btn-warn' : ''}`}
                  onClick={() => handleVisualChange(v)}
                >
                  {v}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="form-group">
            <label htmlFor="reading-value">Valeur {unit ? `(${unit})` : ''}</label>
            <div className="value-input-wrapper">
              <input
                id="reading-value"
                type="number"
                step="0.1"
                value={value}
                onChange={(e) => handleValueChange(e.target.value)}
                placeholder="Saisir la valeur relevée"
                required
                autoFocus
                className={`value-input ${feedback?.severity === 'block' ? 'input-error' : feedback?.severity === 'warn' ? 'input-warn' : value ? 'input-ok' : ''}`}
              />
              {unit && <span className="value-unit">{unit}</span>}
            </div>
            {threshold.max && (
              <div className="threshold-bar">
                <div className="threshold-track">
                  <div className="threshold-range" style={{
                    left: `${(threshold.min || 0) / threshold.max * 100}%`,
                    width: `${((threshold.max - (threshold.min || 0)) / threshold.max) * 100}%`,
                  }} />
                  <div className="threshold-warn" style={{ left: `${threshold.max * 0.85 / threshold.max * 100}%`, width: `${threshold.max * 0.15 / threshold.max * 100}%` }} />
                  {value && !isNaN(parseFloat(value)) && (
                    <div className="threshold-needle" style={{ left: `${Math.min(parseFloat(value) / threshold.max * 100, 100)}%` }} />
                  )}
                </div>
                <div className="threshold-labels">
                  <span>{threshold.min || 0}</span>
                  <span>{threshold.max}</span>
                </div>
              </div>
            )}
          </div>
        )}

        {feedback && (
          <div className={`feedback feedback-${feedback.severity}`}>
            <span className="feedback-icon">
              {feedback.severity === 'block' ? '🔴' : feedback.severity === 'warn' ? '🟡' : '✅'}
            </span>
            <span className="feedback-text">{feedback.message}</span>
          </div>
        )}

        <div className="form-actions">
          <button
            type="submit"
            className="btn-primary btn-full"
            disabled={submitting || (type !== 'visual' && value === '')}
          >
            {submitting ? 'Enregistrement...' : 'Enregistrer le relevé'}
          </button>
        </div>
      </form>
    </div>
  )
}
