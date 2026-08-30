import { useEffect, useState } from 'react'
import Navbar from './components/Navbar'
import Sidebar from './components/Sidebar'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import Inbox from './pages/Inbox'
import EmailDetails from './pages/EmailDetails'
import History from './pages/History'

function pageFromHash() {
  const page = window.location.hash.slice(1)
  return ['dashboard', 'inbox', 'history', 'details'].includes(page) ? page : 'dashboard'
}

export default function App() {
  const [session, setSession] = useState(() => JSON.parse(localStorage.getItem('mailmind-session') || 'null'))
  const [page, setPage] = useState(pageFromHash)
  const [selectedEmail, setSelectedEmail] = useState(null)

  useEffect(() => {
    const onHashChange = () => setPage(pageFromHash())
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])

  function login(nextSession) {
    localStorage.setItem('mailmind-session', JSON.stringify(nextSession))
    setSession(nextSession)
    window.location.hash = 'dashboard'
  }

  function logout() {
    localStorage.removeItem('mailmind-session')
    setSession(null)
  }

  if (!session) return <Login onLogin={login} />
  const content = page === 'inbox'
    ? <Inbox token={session.token} onSelect={email => { setSelectedEmail(email); window.location.hash = 'details' }} />
    : page === 'details' ? <EmailDetails email={selectedEmail} onBack={() => { window.location.hash = 'inbox' }} />
      : page === 'history' ? <History /> : <Dashboard user={session.user} token={session.token} />

  return <div className="app-shell"><Navbar user={session.user} onLogout={logout} /><div className="app-layout"><Sidebar active={page} /><main className="main-content">{content}</main></div><footer className="footer"><span>MAILMIND / 01</span><span>Clearer communication, one reply at a time.</span></footer></div>
}
