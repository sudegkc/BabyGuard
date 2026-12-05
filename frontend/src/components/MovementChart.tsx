
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'


const movementData = [
  { time: '20:00', movement: 12 },
  { time: '21:00', movement: 18 },
  { time: '22:00', movement: 10 },
  { time: '23:00', movement: 25 },
  { time: '00:00', movement: 15 },
  { time: '01:00', movement: 20 },
  { time: '02:00', movement: 8 },
]

function MovementChart() {
  return (
    <div className="panel movement-panel">
      <div className="panel-heading">
        <h3>Movement Activity</h3>
        <span className="chart-label">Last 7 hours</span>
      </div>

      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={movementData}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eeeaf5" />
          <XAxis dataKey="time" />
          <YAxis />
          <Tooltip />
          <Line
            type="monotone"
            dataKey="movement"
            stroke="#9874df"
            strokeWidth={3}
            dot={{ r: 4 }}
            activeDot={{ r: 6 }}
          />
        </LineChart>
      </ResponsiveContainer>

      <p className="chart-note">
        Demonstration data – not connected to AI yet.
      </p>
    </div>
  )
}

export default MovementChart
