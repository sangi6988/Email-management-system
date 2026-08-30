import React, { useState } from 'react'
import { api } from '../services/api'

export default function EmailForm({ token }) {
  const [subject, setSubject] = useState('')
  const [body, setBody] = useState('')
  const [tone, setTone] = useState('professional')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  async function updateTone(nextTone) {
    setTone(nextTone)
    if (!result || !body.trim()) return
    try {
      const replyRes = await fetch('/api/generate-reply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subject, body, category: result.category, tone: nextTone })
      })
      const replyData = await replyRes.json()
      setResult(current => ({ ...current, reply: replyData.reply || '' }))
    } catch (error) {
      // Keep the existing reply visible if a tone refresh is unavailable.
    }
  }

  async function classify() {
    if (!body.trim()) return
    setLoading(true)
    try {
      const classifyRes = await fetch('/api/classify-email', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subject, body })
      })
      const classification = await classifyRes.json()

      const replyRes = await fetch('/api/generate-reply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ subject, body, category: classification.category, tone })
      })
      const replyData = await replyRes.json()

      setResult({
        ...classification,
        reply: replyData.reply || '',
        suggested_reply: replyData.reply || ''
      })
      if (token) await api.saveEmail({ subject, body }, token)
    } catch (error) {
      setResult({
        category: 'Error',
        priority: 'Low',
        reply: 'Unable to generate a reply right now. Please try again.',
        suggested_reply: 'Unable to generate a reply right now. Please try again.'
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="workspace">
      <div className="compose-panel panel">
        <div className="panel-heading">
          <div><span className="step-number">01</span><h2>Bring in an email</h2></div>
          <span className="quiet-label">ANALYSIS READY</span>
        </div>
        <div className="form-fields">
          <label>Subject <input placeholder="What is this about?" value={subject} onChange={e => setSubject(e.target.value)} /></label>
          <label>Message <textarea placeholder="Paste the email you want to understand..." value={body} onChange={e => setBody(e.target.value)} rows={9} /></label>
        </div>
        <div className="compose-footer">
          <span className="character-count">{body.length} characters</span>
          <button className="primary-button" onClick={classify} disabled={loading || !body.trim()}>
            {loading ? 'Thinking...' : 'Classify & draft'} <span aria-hidden="true">↗</span>
          </button>
        </div>
      </div>

      <div className={`result-panel panel ${result ? 'has-result' : ''}`}>
        {!result ? (
          <div className="empty-state">
            <div className="orbit-icon"><span>✦</span></div>
            <p className="eyebrow">A considered response</p>
            <h2>Your insight<br /><em>will appear here.</em></h2>
            <p>Classification and a ready-to-send reply will land here once you submit an email.</p>
          </div>
        ) : (
          <div className="result-content">
            <div className="panel-heading">
              <div><span className="step-number">02</span><h2>MailMind's read</h2></div>
              <span className="confidence">{Math.round((result.confidence || 0) * 100)}% confident</span>
            </div>
            <div className="insight-grid">
              <div><span>Category</span><strong>{result.category}</strong></div>
              <div><span>Priority</span><strong className={`priority-${(result.priority || '').toLowerCase()}`}><i />{result.priority}</strong></div>
              <div><span>Sender's emotion</span><strong>{result.emotion || 'Neutral'}</strong></div>
            </div>
            <div className="reply-block">
              <div className="reply-heading"><span>Suggested reply</span><span className="reply-badge">READY TO EDIT</span></div>
              <p>{result.reply || result.suggested_reply || ''}</p>
            </div>
            <div className="tone-row">
              <span>Reply tone</span>
              <div className="tone-options">{['professional', 'friendly', 'concise'].map(option => <button key={option} className={tone === option ? 'selected' : ''} onClick={() => updateTone(option)}>{option}</button>)}</div>
            </div>
          </div>
        )}
      </div>
    </section>
  )
}
