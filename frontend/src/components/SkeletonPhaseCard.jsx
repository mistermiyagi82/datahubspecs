import React from 'react'
import './SkeletonPhaseCard.css'

export default function SkeletonPhaseCard({ phaseNum }) {
  return (
    <div className="skeleton-phase-card">
      <div className="skeleton-header">
        <div className="skeleton-phase-num">Phase {phaseNum}</div>
        <div className="skeleton-badge" />
      </div>

      <div className="skeleton-summary">
        <div className="skeleton-line short" />
      </div>

      <div className="skeleton-findings">
        <div className="skeleton-line" />
        <div className="skeleton-line medium" />
      </div>
    </div>
  )
}
