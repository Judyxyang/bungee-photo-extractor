export default function LandingPage({ onStart }) {
  const features = [
    { icon: '😊', title: 'Portrait shots', desc: 'Face visible, eyes open, excited expression automatically detected' },
    { icon: '🤸', title: 'Action shots', desc: 'Dramatic poses, arms spread, freefall moments captured' },
    { icon: '📖', title: 'Memory album', desc: 'Beautiful PDF album with your name, location and date' },
    { icon: '📧', title: 'Email delivery', desc: 'Send the album directly to your customer instantly' },
  ]
  return (
    <div>
      <div style={{
        background: 'linear-gradient(135deg, #0B1F3A 0%, #1A3A5C 60%, #0B1F3A 100%)',
        padding: '80px 2rem',
        textAlign: 'center',
        color: '#fff',
      }}>
        <div style={{ fontSize: 56, marginBottom: 16 }}>🪂</div>
        <h1 style={{
          fontFamily: 'Playfair Display, serif',
          fontSize: 'clamp(32px, 5vw, 52px)',
          color: '#C89A2E',
          marginBottom: 16,
          lineHeight: 1.15,
        }}>Turn every jump into<br/>a lasting memory</h1>
        <p style={{ fontSize: 18, color: 'rgba(255,255,255,0.7)', maxWidth: 560, margin: '0 auto 36px', lineHeight: 1.7 }}>
          AI automatically finds the best photos from your bungee jump video
          and creates a beautiful personalised memory album.
        </p>
        <button onClick={onStart} style={{
          background: '#C89A2E',
          color: '#fff',
          border: 'none',
          padding: '14px 36px',
          borderRadius: 10,
          fontSize: 16,
          fontWeight: 600,
          cursor: 'pointer',
          transition: 'transform 0.15s',
        }}
          onMouseOver={e => e.target.style.transform='scale(1.03)'}
          onMouseOut={e => e.target.style.transform='scale(1)'}
        >
          Start extracting photos →
        </button>
      </div>

      <div style={{ maxWidth: 960, margin: '0 auto', padding: '60px 2rem' }}>
        <h2 style={{ textAlign: 'center', fontSize: 26, fontWeight: 600, marginBottom: 8 }}>How it works</h2>
        <p style={{ textAlign: 'center', color: '#6b7280', marginBottom: 40 }}>Four steps, fully automatic</p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 20 }}>
          {[
            ['1', 'Upload video', 'Drop your jump video or paste a YouTube URL'],
            ['2', 'Fill details', 'Enter customer name, location and date'],
            ['3', 'AI analyses', 'Our AI scores every frame for quality and excitement'],
            ['4', 'Download album', 'Get photos and a beautiful PDF memory album'],
          ].map(([n, title, desc]) => (
            <div key={n} style={{
              background: '#fff',
              border: '1px solid rgba(0,0,0,0.06)',
              borderRadius: 12,
              padding: '24px 20px',
              textAlign: 'center',
              boxShadow: '0 1px 3px rgba(0,0,0,0.06)',
            }}>
              <div style={{
                width: 36, height: 36,
                background: '#0B1F3A',
                color: '#C89A2E',
                borderRadius: '50%',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontWeight: 700, fontSize: 16,
                margin: '0 auto 12px',
              }}>{n}</div>
              <div style={{ fontWeight: 600, marginBottom: 6 }}>{title}</div>
              <div style={{ fontSize: 13, color: '#6b7280', lineHeight: 1.5 }}>{desc}</div>
            </div>
          ))}
        </div>

        <h2 style={{ textAlign: 'center', fontSize: 26, fontWeight: 600, margin: '60px 0 8px' }}>What you get</h2>
        <p style={{ textAlign: 'center', color: '#6b7280', marginBottom: 40 }}>AI-powered selection, professionally presented</p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 20 }}>
          {features.map(f => (
            <div key={f.title} style={{
              background: '#fff',
              border: '1px solid rgba(0,0,0,0.06)',
              borderRadius: 12,
              padding: '24px 20px',
              boxShadow: '0 1px 3px rgba(0,0,0,0.06)',
            }}>
              <div style={{ fontSize: 28, marginBottom: 10 }}>{f.icon}</div>
              <div style={{ fontWeight: 600, marginBottom: 6 }}>{f.title}</div>
              <div style={{ fontSize: 13, color: '#6b7280', lineHeight: 1.6 }}>{f.desc}</div>
            </div>
          ))}
        </div>

        <div style={{ textAlign: 'center', marginTop: 56 }}>
          <button onClick={onStart} style={{
            background: '#0B1F3A', color: '#fff', border: 'none',
            padding: '13px 32px', borderRadius: 10, fontSize: 15, fontWeight: 500, cursor: 'pointer',
          }}>Get started now →</button>
        </div>
      </div>
    </div>
  )
}
