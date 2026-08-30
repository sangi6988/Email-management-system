import { useState } from 'react'
import { api } from '../services/api'

export default function Login({ onLogin }) {
  const [registering, setRegistering] = useState(false)
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  async function submit(event) {
    event.preventDefault(); setError('')
    try { onLogin(await (registering ? api.register(form) : api.login(form))) } catch (err) { setError(err.message) }
  }
  return <main className="auth-page"><div className="auth-panel"><span className="brand-mark">M</span><p className="eyebrow">Your intelligent inbox companion</p><h1>{registering ? 'Create your account.' : 'Welcome back.'}</h1><p>Understand the signal in every message and answer with intention.</p><form onSubmit={submit}>{registering && <input required placeholder="Your name" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} />}<input required type="email" placeholder="Email address" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} /><input required minLength="6" type="password" placeholder="Password" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} />{error && <p className="form-error">{error}</p>}<button className="primary-button">{registering ? 'Create account' : 'Sign in'} <span>↗</span></button></form><button className="text-button" onClick={() => setRegistering(!registering)}>{registering ? 'Already have an account? Sign in' : 'New to MailMind? Create an account'}</button></div></main>
}
