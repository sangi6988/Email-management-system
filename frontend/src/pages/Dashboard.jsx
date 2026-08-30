import EmailForm from '../components/EmailForm'
import DashboardCard from '../components/DashboardCard'

export default function Dashboard({ user, token }) {
  return <><section className="page-heading"><p className="eyebrow">Good to see you, {user.name}</p><h1>Make every email <em>sound like you.</em></h1><p>Analyze the sender's intent, emotion, and urgency, then shape a thoughtful response.</p></section><div className="dashboard-stats"><DashboardCard label="Analyzed today" value="4" detail="messages processed" /><DashboardCard label="Avg. confidence" value="92%" detail="classification confidence" /><DashboardCard label="Reply quality" value="4.8/5" detail="team feedback" /></div><EmailForm token={token} /></>
}
