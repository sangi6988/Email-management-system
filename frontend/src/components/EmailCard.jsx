export default function EmailCard({ email, onClick }) {
  return <button className="email-card" onClick={() => onClick(email)}><span className="email-card-meta">{email.sender || 'Incoming email'}</span><strong>{email.subject || '(No subject)'}</strong><span>{email.body.slice(0, 110)}{email.body.length > 110 ? '...' : ''}</span></button>
}
