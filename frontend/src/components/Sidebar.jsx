export default function Sidebar({ active }) {
  return <aside className="sidebar"><p className="eyebrow">Workspace</p><a className={active === 'dashboard' ? 'selected' : ''} href="#dashboard">Overview</a><a className={active === 'inbox' ? 'selected' : ''} href="#inbox">Inbox</a><a className={active === 'history' ? 'selected' : ''} href="#history">Analysis history</a></aside>
}
