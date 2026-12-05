
type StatusCardProps = {
  icon: string
  title: string
  value: string
  detail: string
  tone?: 'positive' | 'neutral'
}

function StatusCard({
  icon,
  title,
  value,
  detail,
  tone = 'positive',
}: StatusCardProps) {
  return (
    <div className="status-card">
      <span className="card-icon">{icon}</span>
      <p>{title}</p>
      <h3>{value}</h3>
      <span className={tone}>{detail}</span>
    </div>
  )
}

export default StatusCard
