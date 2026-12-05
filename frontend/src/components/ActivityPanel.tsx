
const activities = [
  {
    title: 'Monitoring started',
    description: 'System initialized',
  },
  {
    title: 'Camera status',
    description: 'Waiting for connection',
  },
  {
    title: 'AI analysis',
    description: 'Waiting for data',
  },
]

function ActivityPanel() {
  return (
    <div className="panel activity-panel">
      <div className="panel-heading">
        <h3>Recent Activity</h3>
      </div>

      {activities.map((activity, index) => (
        <div className="activity-item" key={index}>
          <span className="activity-dot"></span>
          <div>
            <strong>{activity.title}</strong>
            <p>{activity.description}</p>
          </div>
        </div>
      ))}
    </div>
  )
}

export default ActivityPanel
