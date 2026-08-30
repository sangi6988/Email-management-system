export default function DashboardCard({ label, value, detail }) {
  return <div className="dashboard-card"><span>{label}</span><strong>{value}</strong><small>{detail}</small></div>
}
