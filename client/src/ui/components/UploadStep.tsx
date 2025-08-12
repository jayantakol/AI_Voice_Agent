import React, { useState } from 'react'
import axios from 'axios'

export function UploadStep({ onUploaded }: { onUploaded: (path: string) => void }) {
  const [file, setFile] = useState<File | null>(null)
  const [status, setStatus] = useState<string>('')

  const handleUpload = async () => {
    if (!file) return
    setStatus('Uploading...')
    const form = new FormData()
    form.append('file', file)
    const res = await axios.post('/api/voice/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    const uploadPath = res.data.path
    setStatus('Cloning voice...')
    const cloneForm = new FormData()
    cloneForm.append('upload_path', uploadPath)
    cloneForm.append('name', 'Cloned Voice')
    const cloneRes = await axios.post('/api/voice/clone', cloneForm)
    setStatus('Voice cloned successfully.')
    onUploaded(uploadPath)
  }

  return (
    <div className="card">
      <h3>1. Upload or record a voice sample</h3>
      <p>Recording tip: Speak naturally in a quiet room for 10–30 seconds.</p>
      <input type="file" accept="audio/*" onChange={(e) => setFile(e.target.files?.[0] || null)} />
      <button disabled={!file} onClick={handleUpload}>Upload & Clone</button>
      <div className="status">{status}</div>
    </div>
  )
} 