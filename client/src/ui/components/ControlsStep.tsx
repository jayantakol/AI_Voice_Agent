import React from 'react'

export function ControlsStep({ speed, clarity, onSpeedChange, onClarityChange }: {
  speed: number,
  clarity: number,
  onSpeedChange: (v: number) => void,
  onClarityChange: (v: number) => void
}) {
  return (
    <div className="card">
      <h3>5. Voice synthesis controls (optional)</h3>
      <div className="control">
        <label>Speed: {speed.toFixed(2)}</label>
        <input type="range" min={0.8} max={1.2} step={0.01} value={speed} onChange={(e) => onSpeedChange(parseFloat(e.target.value))} />
      </div>
      <div className="control">
        <label>Clarity: {clarity.toFixed(2)}</label>
        <input type="range" min={0} max={1} step={0.01} value={clarity} onChange={(e) => onClarityChange(parseFloat(e.target.value))} />
      </div>
    </div>
  )
} 