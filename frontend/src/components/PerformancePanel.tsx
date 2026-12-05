
const comparisons = [
  { label: 'Movement Events', previous: 15, current: 12 },
  { label: 'Visibility Events', previous: 5, current: 3 },
  { label: 'Total Alerts', previous: 4, current: 2 },
]

function PerformancePanel() {
  return (
    <div className="panel performance-panel">
      <div className="panel-heading">
        <h3>Performance Comparison</h3>
        <span>Demo data</span>
      </div>

      <div className="comparison-header">
        <span>Metric</span>
        <span>Previous</span>
        <span>Current</span>
      </div>

      {comparisons.map((item) => (
        <div className="comparison-row" key={item.label}>
          <strong>{item.label}</strong>
          <span>{item.previous}</span>
          <span>{item.current}</span>
        </div>
      ))}
      
      <p className="comparison-note">
        Sample comparison data – not actual monitoring results.
      </p>
    </div>
  )
}

export default PerformancePanel
