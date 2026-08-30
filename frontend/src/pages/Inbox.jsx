import { useEffect, useState } from 'react'
import EmailCard from '../components/EmailCard'
import { api } from '../services/api'

export default function Inbox({ token, onSelect }) {
  const [emails, setEmails] = useState([])
  const [error, setError] = useState('')
  useEffect(() => { api.listEmails(token).then(setEmails).catch(err => setError(err.message)) }, [token])
  return <section className="page-section"><div className="page-heading compact"><p className="eyebrow">Your messages</p><h1>Inbox</h1><p>Saved emails ready for analysis.</p></div>{error && <p className="form-error">{error}</p>}<div className="email-list">{emails.length ? emails.map(email => <EmailCard key={email.id} email={email} onClick={onSelect} />) : <p className="empty-copy">No saved emails yet. Analyze one from the dashboard to build your inbox.</p>}</div></section>
}
