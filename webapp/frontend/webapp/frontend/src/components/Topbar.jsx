export default function Topbar({ page, onNav }) {
  return (
    <header style={{
      background: '#0B1F3A',
      padding: '0 2rem',
      height: 56,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      flexShrink: 0,
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
        <div style={{
          width: 34, height: 34,
          background: '#C89A2E',
          borderRadius: 8,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 18,
        }}>🪂</div>
        <span style={{
          fontFamily: 'Playfair Display, serif',
          color: '#fff',
          fontSize: 18,
          letterSpacing: '0.01em',
        }}>BungeeAI</span>
        <span style={{ color: 'rgba(255,255,255,0.35)', fontSize: 13 }}>Photo Extractor</span>
      </div>
      <nav style={{ display: 'flex', gap: 6 }}>
        {[['landing','Home'], ['dashboard','Extract'], ['results','Results']].map(([key, label]) => (
          <button key={key} onClick={() => onNav(key)} style={{
            background: page === key ? '#C89A2E' : 'transparent',
            border: '1px solid ' + (page === key ? '#C89A2E' : 'rgba(255,255,255,0.2)'),
            color: page === key ? '#fff' : 'rgba(255,255,255,0.65)',
            padding: '5px 16px',
            borderRadius: 6,
            fontSize: 13,
            fontWeight: 500,
            transition: 'all 0.15s',
          }}>{label}</button>
        ))}
      </nav>
    </header>
  )
}
