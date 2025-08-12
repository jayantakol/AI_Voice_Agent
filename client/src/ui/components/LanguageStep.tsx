import React from 'react'

const LANGS = ['Hindi', 'Bengali', 'Oriya', 'English', 'Spanish']

export function LanguageStep({ value, onChange }: { value: string, onChange: (v: string) => void }) {
  return (
    <div className="card">
      <h3>2. Select the output language</h3>
      <select value={value} onChange={(e) => onChange(e.target.value)}>
        {LANGS.map(l => <option key={l} value={l}>{l}</option>)}
      </select>
    </div>
  )
} 