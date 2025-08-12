import React, { useState } from 'react'
import axios from 'axios'

export function GenerateStep({
  uploadPath,
  voiceProfileId,
  onVoiceProfileId,
  language,
  speakerType,
  text,
  speed,
  clarity,
  onAudioUrl
}: {
  uploadPath: string | null
  voiceProfileId: string | null
  onVoiceProfileId: (id: string) => void
  language: string
  speakerType: string
  text: string
  speed: number
  clarity: number
  onAudioUrl: (url: string) => void
}) {
  const [status, setStatus] = useState('')

  const handleGenerate = async () => {
    try {
      setStatus('Preparing voice...')
      let vid = voiceProfileId
      if (!vid && uploadPath) {
        const form = new FormData()
        form.append('upload_path', uploadPath)
        form.append('name', 'Cloned Voice')
        const cloneRes = await axios.post('/api/voice/clone', form)
        vid = cloneRes.data.voice_profile_id
        onVoiceProfileId(vid)
      }
      if (!vid) {
        setStatus('Please upload and clone a voice first.')
        return
      }

      setStatus('Generating speech...')
      const res = await axios.post('/api/voice/generate', {
        text,
        language,
        voice_profile_id: vid,
        speaker_type: speakerType,
        speed,
        clarity
      })
      const audioPath = res.data.audio_file
      onAudioUrl(audioPath)
      setStatus('Done.')
    } catch (e: any) {
      setStatus('Error: ' + (e?.response?.data?.detail || e.message))
    }
  }

  return (
    <div className="card">
      <h3>6. Generate</h3>
      <button onClick={handleGenerate}>Generate Voice</button>
      <div className="status">{status}</div>
    </div>
  )
} 