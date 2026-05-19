import { useState, useEffect } from 'react'
import toast from 'react-hot-toast'
import { getPhotos, getJobStatus, photoUrl, albumDownloadUrl, sendEmail } from '../api'

export default function ResultsPage({ jobId, onBack }) {
  const [photos, setPhotos]   = useState([])
  const [job, setJob]         = useState(null)
  const [filter, setFilter]   = useState('all')
  const [selected, setSelected] = useState(new Set())
  const [email, setEmail]     = useState('')
  const [sending, setSending] = useState(false)
  const [imgErrors, setImgErrors] = useState(new Set())

  useEffect(() => {
    if (!jobId) return
    Promise.all([getPhotos(jobId), getJobStatus(jobId)])
      .then(([photoData, jobData]) => {
        setPhotos(photoData.photos || [])
        setJob(jobData)
        setSelected(new Set((photoData.photos || []).map(p => p.filename)))
      })
      .catch(() => toast.error('Failed to load results'))
  }, [jobId])

  const filtered = photos.filter(p => filter === 'all' || p.type === filter)

  const toggle = (filename) => {
    setSelected(prev => {
      const next = new Set(prev)
      next.has(filename) ? next.delete(filename) : next.add(filename)
      return next
    })
  }

  const handleEmail = async () => {
    if (!email.trim()) { toast.error('Please enter customer email'); return }
    setSending(true)
    try {
      await sendEmail(jobId, email)
      toast.success('Album sent to ' + email)
    } catch(e) {
      toast.error('Email failed — check SMTP settings in config')
    } finally { setSending(false) }
  }

  const card = { background: '#fff', border: '1px solid rgba(0,0,0,0.07)', borderRadius: 12, boxShadow: '0 1px 3px rgba(0,0,0,0.06)' }

  return (
    <div style={{ maxWidth: 1100, margin: '0 auto', padding: '32px 20px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 28 }}>
        <div>
          <button onClick={onBack} style={{
            background: 'transparent', border: 'none', color: '#6b7280',
            fontSize: 13, cursor: 'pointer', marginBottom: 6, padding: 0,
          }}>← Back to dashboard</button>
          <h1 style={{ fontFamily: 'Playfair Display, serif', fontSize: 28 }}>
            Results {job && '— ' + job.customer_name}
          </h1>
          {job && <p style={{ color: '#6b7280', fontSize: 14, marginTop: 4 }}>
            {job.base_name} · {job.jump_date} · Job ID: {jobId}
          </p>}
        </div>
        <div style={{ display: 'flex', gap: 28, textAlign: 'center' }}>
          {[
            [photos.filter(p=>p.type==='portrait').length, 'Portrait'],
            [photos.filter(p=>p.type==='action').length, 'Action'],
            [selected.size, 'Selected'],
          ].map(([n, label]) => (
            <div key={label}>
              <div style={{ fontSize: 28, fontWeight: 600, color: '#0B1F3A' }}>{n}</div>
              <div style={{ fontSize: 12, color: '#9ca3af' }}>{label}</div>
            </div>
          ))}
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 300px', gap: 20, alignItems: 'start' }}>

        {/* Photo grid */}
        <div style={card}>
          <div style={{ padding: '16px 20px', borderBottom: '1px solid rgba(0,0,0,0.06)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <div style={{ fontWeight: 600, fontSize: 15 }}>Extracted photos</div>
            <div style={{ display: 'flex', gap: 6 }}>
              {['all','portrait','action'].map(f => (
                <button key={f} onClick={() => setFilter(f)} style={{
                  padding: '4px 12px', borderRadius: 20, fontSize: 12, fontWeight: 500,
                  background: filter === f ? '#0B1F3A' : 'transparent',
                  color: filter === f ? '#fff' : '#6b7280',
                  border: '1px solid ' + (filter === f ? '#0B1F3A' : 'rgba(0,0,0,0.12)'),
                  cursor: 'pointer', transition: 'all 0.15s', textTransform: 'capitalize',
                }}>{f}</button>
              ))}
            </div>
          </div>

          {filtered.length === 0 ? (
            <div style={{ padding: '60px', textAlign: 'center', color: '#9ca3af' }}>
              <div style={{ fontSize: 40, marginBottom: 12 }}>📷</div>
              <p>No photos yet. Start an extraction first.</p>
            </div>
          ) : (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))', gap: 12, padding: '16px' }}>
              {filtered.map(photo => {
                const isSel = selected.has(photo.filename)
                const hasErr = imgErrors.has(photo.filename)
                return (
                  <div key={photo.filename} onClick={() => toggle(photo.filename)} style={{
                    position: 'relative', borderRadius: 10, overflow: 'hidden',
                    cursor: 'pointer', border: '2px solid ' + (isSel ? '#C89A2E' : 'transparent'),
                    transition: 'all 0.15s', aspectRatio: '4/3',
                    background: '#f3f4f6',
                    boxShadow: isSel ? '0 0 0 3px rgba(200,154,46,0.2)' : 'none',
                  }}>
                    {hasErr ? (
                      <div style={{ width: '100%', height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 4 }}>
                        <span style={{ fontSize: 28 }}>{photo.type === 'portrait' ? '😊' : '🤸'}</span>
                        <span style={{ fontSize: 11, color: '#9ca3af' }}>{photo.timestamp}</span>
                      </div>
                    ) : (
                      <img
                        src={photoUrl(jobId, photo.filename)}
                        alt={photo.type + ' shot'}
                        style={{ width: '100%', height: '100%', objectFit: 'cover', display: 'block' }}
                        onError={() => setImgErrors(prev => new Set([...prev, photo.filename]))}
                      />
                    )}
                    <div style={{
                      position: 'absolute', top: 6, left: 6,
                      background: photo.type === 'portrait' ? 'rgba(11,31,58,0.85)' : 'rgba(232,93,4,0.85)',
                      color: '#fff', fontSize: 10, fontWeight: 600,
                      padding: '2px 7px', borderRadius: 20, textTransform: 'capitalize',
                    }}>{photo.type}</div>
                    <div style={{
                      position: 'absolute', top: 6, right: 6,
                      background: 'rgba(0,0,0,0.55)', color: '#fff',
                      fontSize: 10, padding: '2px 6px', borderRadius: 4,
                    }}>{photo.score}</div>
                    {isSel && (
                      <div style={{
                        position: 'absolute', bottom: 6, right: 6,
                        width: 22, height: 22, borderRadius: '50%',
                        background: '#C89A2E', display: 'flex', alignItems: 'center', justifyContent: 'center',
                        color: '#fff', fontSize: 12, fontWeight: 700,
                      }}>✓</div>
                    )}
                    <div style={{
                      position: 'absolute', bottom: 6, left: 6,
                      background: 'rgba(0,0,0,0.55)', color: '#fff',
                      fontSize: 10, padding: '2px 6px', borderRadius: 4,
                    }}>{photo.timestamp}</div>
                  </div>
                )
              })}
            </div>
          )}
        </div>

        {/* Right panel */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>

          {/* Album cover preview */}
          <div style={{ ...card, padding: 0, overflow: 'hidden' }}>
            <div style={{
              background: 'linear-gradient(135deg, #0B1F3A, #1A3A5C)',
              padding: '28px 20px', textAlign: 'center', color: '#fff',
            }}>
              <div style={{ fontSize: 12, color: '#C89A2E', fontWeight: 600, letterSpacing: '0.1em', marginBottom: 6 }}>BUNGEE JUMP</div>
              <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.5)', marginBottom: 12 }}>MEMORY ALBUM</div>
              <div style={{ width: 40, height: 1, background: 'rgba(200,154,46,0.4)', margin: '0 auto 12px' }} />
              <div style={{ fontSize: 18, fontWeight: 600, letterSpacing: '0.05em' }}>
                {job ? job.customer_name.toUpperCase() : '—'}
              </div>
              <div style={{ fontSize: 11, color: 'rgba(255,255,255,0.5)', marginTop: 6 }}>
                {job ? job.base_name + ' · ' + job.jump_date : ''}
              </div>
            </div>
            <div style={{ padding: '16px' }}>
              <a href={albumDownloadUrl(jobId)} download style={{
                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
                width: '100%', padding: '11px', borderRadius: 8,
                background: '#C89A2E', color: '#fff', textDecoration: 'none',
                fontSize: 14, fontWeight: 600, transition: 'all 0.15s',
              }}>📥 Download PDF Album</a>
            </div>
          </div>

          {/* Download photos */}
          <div style={{ ...card, padding: 16 }}>
            <div style={{ fontWeight: 600, marginBottom: 12, fontSize: 14 }}>Download photos</div>
            <div style={{ display: 'grid', gap: 8 }}>
              <button onClick={() => toast.success('Downloading ' + selected.size + ' selected photos...')} style={{
                padding: '9px', borderRadius: 8, fontSize: 13, fontWeight: 500,
                background: '#0B1F3A', color: '#fff', border: 'none', cursor: 'pointer',
              }}>⬇ Download selected ({selected.size})</button>
              <button onClick={() => {
                photos.forEach(p => {
                  const a = document.createElement('a')
                  a.href = photoUrl(jobId, p.filename)
                  a.download = p.filename
                  a.click()
                })
              }} style={{
                padding: '9px', borderRadius: 8, fontSize: 13, fontWeight: 500,
                background: 'transparent', color: '#374151',
                border: '1px solid rgba(0,0,0,0.12)', cursor: 'pointer',
              }}>⬇ Download all ({photos.length})</button>
            </div>
          </div>

          {/* Email */}
          <div style={{ ...card, padding: 16 }}>
            <div style={{ fontWeight: 600, marginBottom: 4, fontSize: 14 }}>Email album to customer</div>
            <p style={{ fontSize: 12, color: '#9ca3af', marginBottom: 12, lineHeight: 1.5 }}>
              Send the PDF album directly to the customer's inbox.
            </p>
            <input
              type="email" placeholder="customer@email.com"
              value={email} onChange={e => setEmail(e.target.value)}
              style={{ marginBottom: 8 }}
            />
            <button onClick={handleEmail} disabled={sending} style={{
              width: '100%', padding: '9px', borderRadius: 8, fontSize: 13, fontWeight: 600,
              background: sending ? '#d1d5db' : '#0B1F3A', color: '#fff',
              border: 'none', cursor: sending ? 'not-allowed' : 'pointer',
            }}>
              {sending ? 'Sending...' : '📧 Send album'}
            </button>
          </div>

          {/* Quote */}
          <div style={{ ...card, padding: 16, borderLeft: '3px solid #C89A2E', borderRadius: '0 12px 12px 0' }}>
            <p style={{ fontSize: 13, color: '#374151', lineHeight: 1.7, fontStyle: 'italic' }}>
              "You didn't just jump — you flew."
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}
