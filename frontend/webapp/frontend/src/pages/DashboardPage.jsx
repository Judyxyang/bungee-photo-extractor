import { useState, useRef } from 'react'
import toast from 'react-hot-toast'
import { startExtraction, getJobStatus } from '../api'

const STEPS = [
  { pct: 10, msg: 'Queued...' },
  { pct: 25, msg: 'Downloading video...' },
  { pct: 50, msg: 'Analysing frames...' },
  { pct: 75, msg: 'Scoring faces, eyes & poses...' },
  { pct: 90, msg: 'Selecting best shots...' },
  { pct: 100, msg: 'Generating album...' },
]

export default function DashboardPage({ onComplete }) {
  const [source, setSource]     = useState('youtube')
  const [ytUrl, setYtUrl]       = useState('https://www.youtube.com/watch?v=VYBbm9fhbgw')
  const [file, setFile]         = useState(null)
  const [dragging, setDragging] = useState(false)
  const [name, setName]         = useState('')
  const [base, setBase]         = useState('')
  const [jumpDate, setJumpDate] = useState('')
  const [portrait, setPortrait] = useState(6)
  const [action, setAction]     = useState(4)
  const [skip, setSkip]         = useState(5)
  const [loading, setLoading]   = useState(false)
  const [progress, setProgress] = useState(0)
  const [progressMsg, setProgressMsg] = useState('')
  const fileRef = useRef()
  const pollRef = useRef()

  const handleDrop = (e) => {
    e.preventDefault(); setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f) { setFile(f); setSource('file') }
  }

  const pollJob = (jobId) => {
    pollRef.current = setInterval(async () => {
      try {
        const job = await getJobStatus(jobId)
        setProgress(job.progress || 0)
        setProgressMsg(job.message || '')
        if (job.status === 'complete') {
          clearInterval(pollRef.current)
          setLoading(false)
          toast.success('Photos extracted successfully!')
          onComplete(jobId)
        } else if (job.status === 'error') {
          clearInterval(pollRef.current)
          setLoading(false)
          toast.error('Error: ' + job.message)
        }
      } catch(e) {
        clearInterval(pollRef.current)
        setLoading(false)
        toast.error('Connection error')
      }
    }, 2000)
  }

  const handleSubmit = async () => {
    if (!name.trim()) { toast.error('Please enter customer name'); return }
    if (!base.trim()) { toast.error('Please enter bungee location'); return }
    if (source === 'youtube' && !ytUrl.trim()) { toast.error('Please enter YouTube URL'); return }
    if (source === 'file' && !file) { toast.error('Please select a video file'); return }

    setLoading(true); setProgress(5); setProgressMsg('Starting...')

    try {
      const fd = new FormData()
      if (source === 'youtube') fd.append('youtube_url', ytUrl)
      else fd.append('video_file', file)
      fd.append('customer_name', name)
      fd.append('base_name', base)
      fd.append('jump_date', jumpDate || new Date().toISOString().split('T')[0])
      fd.append('top_portrait', portrait)
      fd.append('top_action', action)
      fd.append('frame_skip', skip)
      fd.append('detector', 'opencv')

      const { job_id } = await startExtraction(fd)
      const cleanId = String(job_id).replace(/"/g, '')
      toast.success('Job started! ID: ' + cleanId)
      pollJob(cleanId)
    } catch(e) {
      setLoading(false)
      toast.error(e.response?.data?.detail || 'Failed to start job')
    }
  }

  const card = { background: '#fff', border: '1px solid rgba(0,0,0,0.07)', borderRadius: 12, padding: '24px', boxShadow: '0 1px 3px rgba(0,0,0,0.06)' }
  const label = { fontSize: 12, fontWeight: 600, color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'block', marginBottom: 6 }

  return (
    <div style={{ maxWidth: 900, margin: '0 auto', padding: '32px 20px' }}>
      <h1 style={{ fontFamily: 'Playfair Display, serif', fontSize: 28, marginBottom: 6 }}>Extract Photos</h1>
      <p style={{ color: '#6b7280', marginBottom: 28, fontSize: 15 }}>Upload a video or paste a YouTube URL to get started.</p>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: 20 }}>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>

          {/* Video Source */}
          <div style={card}>
            <div style={{ display: 'flex', gap: 8, marginBottom: 20 }}>
              {['youtube','file'].map(s => (
                <button key={s} onClick={() => setSource(s)} style={{
                  flex: 1, padding: '9px', borderRadius: 8, fontSize: 13, fontWeight: 500,
                  background: source === s ? '#0B1F3A' : 'transparent',
                  color: source === s ? '#fff' : '#6b7280',
                  border: '1px solid ' + (source === s ? '#0B1F3A' : 'rgba(0,0,0,0.12)'),
                  transition: 'all 0.15s',
                }}>
                  {s === 'youtube' ? '▶ YouTube URL' : '📁 Upload File'}
                </button>
              ))}
            </div>

            {source === 'youtube' ? (
              <div>
                <span style={label}>YouTube URL</span>
                <input value={ytUrl} onChange={e => setYtUrl(e.target.value)}
                  placeholder="https://www.youtube.com/watch?v=..." />
              </div>
            ) : (
              <div
                onDragOver={e => { e.preventDefault(); setDragging(true) }}
                onDragLeave={() => setDragging(false)}
                onDrop={handleDrop}
                onClick={() => fileRef.current.click()}
                style={{
                  border: '2px dashed ' + (dragging ? '#C89A2E' : 'rgba(0,0,0,0.15)'),
                  borderRadius: 10, padding: '32px', textAlign: 'center',
                  cursor: 'pointer', transition: 'all 0.15s',
                  background: dragging ? 'rgba(200,154,46,0.05)' : 'transparent',
                }}>
                <div style={{ fontSize: 32, marginBottom: 8 }}>📤</div>
                <div style={{ fontWeight: 500, marginBottom: 4 }}>
                  {file ? file.name : 'Drop video file here'}
                </div>
                <div style={{ fontSize: 12, color: '#9ca3af' }}>MP4, MOV, AVI — up to 2GB</div>
                <input ref={fileRef} type="file" accept="video/*" style={{ display: 'none' }}
                  onChange={e => { if(e.target.files[0]) setFile(e.target.files[0]) }} />
              </div>
            )}
          </div>

          {/* Customer Details */}
          <div style={card}>
            <div style={{ fontWeight: 600, marginBottom: 16 }}>Customer details</div>
            <div style={{ display: 'grid', gap: 14 }}>
              <div>
                <span style={label}>Customer name *</span>
                <input value={name} onChange={e => setName(e.target.value)} placeholder="e.g. Sarah Lee" />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div>
                  <span style={label}>Bungee location *</span>
                  <input value={base} onChange={e => setBase(e.target.value)} placeholder="e.g. Whistler Bungee" />
                </div>
                <div>
                  <span style={label}>Jump date</span>
                  <input type="date" value={jumpDate} onChange={e => setJumpDate(e.target.value)} />
                </div>
              </div>
            </div>
          </div>

          {/* Settings */}
          <div style={card}>
            <div style={{ fontWeight: 600, marginBottom: 16 }}>Extraction settings</div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: 12 }}>
              {[
                ['Portrait shots', portrait, setPortrait, 1, 20],
                ['Action shots', action, setAction, 1, 20],
                ['Frame interval', skip, setSkip, 1, 30],
              ].map(([lbl, val, set, min, max]) => (
                <div key={lbl}>
                  <span style={label}>{lbl}</span>
                  <input type="number" value={val} min={min} max={max}
                    onChange={e => set(Number(e.target.value))} />
                </div>
              ))}
            </div>
            <p style={{ fontSize: 12, color: '#9ca3af', marginTop: 10 }}>
              Lower frame interval = more thorough but slower. Recommended: 5.
            </p>
          </div>
        </div>

        {/* Right column — submit */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div style={{ ...card, background: '#0B1F3A', color: '#fff' }}>
            <div style={{ fontFamily: 'Playfair Display, serif', fontSize: 20, color: '#C89A2E', marginBottom: 8 }}>
              Ready to extract?
            </div>
            <p style={{ fontSize: 13, color: 'rgba(255,255,255,0.6)', lineHeight: 1.6, marginBottom: 20 }}>
              AI will analyse every frame and automatically pick the best portrait and action shots.
            </p>

            {loading && (
              <div style={{ marginBottom: 20 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6, fontSize: 13 }}>
                  <span style={{ color: 'rgba(255,255,255,0.7)' }}>{progressMsg}</span>
                  <span style={{ color: '#C89A2E', fontWeight: 600 }}>{progress}%</span>
                </div>
                <div style={{ background: 'rgba(255,255,255,0.1)', borderRadius: 4, height: 6, overflow: 'hidden' }}>
                  <div style={{
                    height: '100%', borderRadius: 4, background: '#C89A2E',
                    width: progress + '%', transition: 'width 0.4s ease',
                  }} />
                </div>
              </div>
            )}

            <button onClick={handleSubmit} disabled={loading} style={{
              width: '100%', padding: '12px', borderRadius: 10,
              background: loading ? 'rgba(255,255,255,0.1)' : '#C89A2E',
              color: '#fff', border: 'none', fontSize: 15, fontWeight: 600,
              cursor: loading ? 'not-allowed' : 'pointer', transition: 'all 0.2s',
            }}>
              {loading ? 'Processing...' : '✨ Extract photos'}
            </button>
          </div>

          <div style={{ ...card, border: '1px solid rgba(200,154,46,0.3)' }}>
            <div style={{ fontWeight: 600, marginBottom: 12, fontSize: 14 }}>What happens next</div>
            {[
              ['🔍', 'AI scores 880+ frames'],
              ['😊', 'Best faces & eyes selected'],
              ['🤸', 'Dramatic action shots picked'],
              ['📖', 'PDF album generated'],
              ['📧', 'Send to customer instantly'],
            ].map(([icon, text]) => (
              <div key={text} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '7px 0',
                borderBottom: '1px solid rgba(0,0,0,0.04)', fontSize: 13, color: '#374151' }}>
                <span style={{ fontSize: 16 }}>{icon}</span>{text}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
