
const reportData = [
  { label: 'Monitoring Duration', value: '7 hours' },
  { label: 'Movement Events', value: '12' },
  { label: 'Visibility Events', value: '3' },
  { label: 'Total Alerts', value: '2' },
]

function ReportsPanel() {
  return (
    <div className="panel reports-panel">
      <div className="panel-heading">
        <h3>Night Monitoring Report</h3>
        <span className="report-date">Demo Report</span>
      </div>

      <div className="report-grid">
        {reportData.map((item) => (
          <div className="report-card" key={item.label}>
            <p>{item.label}</p>
            <h3>{item.value}</h3>
          </div>
        ))}
      </div>

      <div className="report-footer">
        <p>Report generated from demonstration data.</p>
        <span>BabyGuard Monitoring System</span>
      </div>
    </div>
  )
}

export default ReportsPanel
