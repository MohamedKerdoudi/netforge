const CRIT_COLORS = {
  high: '#dc2626',
  medium: '#f59e0b',
  low: '#22c55e',
}

export default function AssetCard({ asset, priorityScore, inspectedCount, totalCount, onSelect }) {
  const critColor = CRIT_COLORS[asset.criticality] || '#6b7280'
  const allInspected = inspectedCount >= totalCount

  return (
    <button className="asset-card" onClick={() => onSelect(asset)}>
      <div className="asset-card-header">
        <span className="asset-tag">{asset.tag}</span>
        <span className="asset-criticality" style={{ backgroundColor: critColor }}>
          {asset.criticality}
        </span>
      </div>
      <div className="asset-card-body">
        <span className="asset-type">{asset.type}</span>
        <span className="asset-location">{asset.location}</span>
      </div>
      <div className="asset-card-footer">
        <span className={`asset-status ${allInspected ? 'done' : 'pending'}`}>
          {allInspected ? 'FAIT' : 'À FAIRE'}
        </span>
        {priorityScore !== undefined && (
          <span className="asset-priority">Priorité: {priorityScore}</span>
        )}
      </div>
    </button>
  )
}
