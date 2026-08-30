export default function EmailDetails({ email, onBack }) {
  if (!email) return null
  return <section className="page-section"><button className="text-button" onClick={onBack}>← Back to inbox</button><div className="detail-panel"><p className="eyebrow">Email details</p><h1>{email.subject || '(No subject)'}</h1><p className="email-card-meta">{email.sender || 'Incoming email'} · {email.received_at}</p><p className="email-body">{email.body}</p><a className="primary-button inline-button" href="#dashboard">Analyze this email ↗</a></div></section>
}
