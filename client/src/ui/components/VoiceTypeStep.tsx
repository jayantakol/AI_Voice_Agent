import React from 'react'

const TYPES = [
  'Baby (0–2 years)',
  'Young Child (3–7)',
  'Boy (8–12)',
  'Girl (8–12)',
  'Teenage Boy (13–18)',
  'Teenage Girl (13–18)',
  'Adult Man (18–50)',
  'Adult Woman (18–50)',
  'Elderly Man (50+)',
  'Elderly Woman (50+)'
]

export function VoiceTypeStep({ value, onChange }: { value: string, onChange: (v: string) => void }) {
  return (
    <div className="card">
      <h3>3. Choose the voice type</h3>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {TYPES.map(t => <option key={t} value={t}>{t}</option>)}
      </select>
    </div>
  )
} 