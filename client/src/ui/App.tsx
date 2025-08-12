import React, { useState } from 'react'
import { UploadStep } from './components/UploadStep'
import { LanguageStep } from './components/LanguageStep'
import { VoiceTypeStep } from './components/VoiceTypeStep'
import { TextStep } from './components/TextStep'
import { ControlsStep } from './components/ControlsStep'
import { GenerateStep } from './components/GenerateStep'
import './styles.css'

export default function App() {
  const [uploadPath, setUploadPath] = useState<string | null>(null)
  const [voiceProfileId, setVoiceProfileId] = useState<string | null>(null)
  const [language, setLanguage] = useState<string>('Hindi')
  const [speakerType, setSpeakerType] = useState<string>('Adult Woman (18–50)')
  const [text, setText] = useState<string>('नमस्ते, यह एक परीक्षण है!')
  const [speed, setSpeed] = useState<number>(1.0)
  const [clarity, setClarity] = useState<number>(0.1)
  const [audioUrl, setAudioUrl] = useState<string | null>(null)

  return (
    <div className="container">
      <h1>AI Voice Generation Agent</h1>
      <p>Welcome! Upload a voice sample, and I’ll clone it to generate speech in multiple languages. Which language do you want to use first?</p>

      <section>
        <UploadStep onUploaded={(path) => setUploadPath(path)} />
      </section>

      <section>
        <LanguageStep value={language} onChange={setLanguage} />
      </section>

      <section>
        <VoiceTypeStep value={speakerType} onChange={setSpeakerType} />
      </section>

      <section>
        <TextStep value={text} onChange={setText} />
      </section>

      <section>
        <ControlsStep speed={speed} clarity={clarity} onSpeedChange={setSpeed} onClarityChange={setClarity} />
      </section>

      <section>
        <GenerateStep
          uploadPath={uploadPath}
          voiceProfileId={voiceProfileId}
          onVoiceProfileId={setVoiceProfileId}
          language={language}
          speakerType={speakerType}
          text={text}
          speed={speed}
          clarity={clarity}
          onAudioUrl={setAudioUrl}
        />
      </section>

      {audioUrl && (
        <section>
          <h3>Your voice clone is ready!</h3>
          <audio controls src={audioUrl}></audio>
          <div>
            <a href={audioUrl} download>Download</a>
          </div>
        </section>
      )}
    </div>
  )
} 