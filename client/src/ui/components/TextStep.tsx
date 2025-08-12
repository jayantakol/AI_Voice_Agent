import React from 'react'

export function TextStep({ value, onChange }: { value: string, onChange: (v: string) => void }) {
  return (
    <div className="card">
      <h3>4. Type the text to speak</h3>
      <textarea value={value} onChange={(e) => onChange(e.target.value)} rows={4} />
      <p className="hint">Example: 'नमस्ते, यह एक परीक्षण है!'</p>
    </div>
  )
} 