export default function Navbar({ user, onLogout }) {
  return <header className="topbar"><a className="brand" href="#dashboard"><span className="brand-mark">M</span><span>mailmind</span></a><nav className="main-nav"><a href="#dashboard">Dashboard</a><a href="#inbox">Inbox</a><a href="#history">History</a></nav><div className="topbar-status"><span className="status-dot" /> AI assistant online</div><span className="user-name">{user?.name || 'Guest'}</span><button className="new-analysis" onClick={onLogout}>Sign out</button></header>
}
