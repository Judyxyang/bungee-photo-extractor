import { useState } from 'react'
import { Toaster } from 'react-hot-toast'
import Topbar from './components/Topbar'
import LandingPage from './pages/LandingPage'
import DashboardPage from './pages/DashboardPage'
import ResultsPage from './pages/ResultsPage'

export default function App() {
  const [page, setPage] = useState('landing')
  const [jobId, setJobId] = useState(null)

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Toaster position="bottom-right" toastOptions={{
        style: { fontFamily: 'DM Sans', fontSize: 14 }
      }} />
      <Topbar page={page} onNav={setPage} />
      <main style={{ flex: 1 }}>
        {page === 'landing'   && <LandingPage   onStart={() => setPage('dashboard')} />}
        {page === 'dashboard' && <DashboardPage onComplete={(id) => { setJobId(id); setPage('results') }} />}
        {page === 'results'   && <ResultsPage   jobId={jobId} onBack={() => setPage('dashboard')} />}
      </main>
    </div>
  )
}
