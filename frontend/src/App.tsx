
import './App.css'

import Sidebar from './components/Sidebar'
import StatusCard from './components/StatusCard'
import CameraPanel from './components/CameraPanel'
import ActivityPanel from './components/ActivityPanel'
import MovementChart from './components/MovementChart'
import NotificationPanel from './components/NotificationPanel'
import EventHistory from './components/EventHistory'
import ReportsPanel from './components/ReportsPanel'
import PerformancePanel from './components/PerformancePanel'

function App() {
  return (
    <div className="app">
      <Sidebar />

      <main className="main-content">
        <header className="topbar">
          <div>
            <h1>Dashboard</h1>
            <p>Welcome to your baby's monitoring center.</p>
          </div>

          <div className="parent-profile">
            <span>Parent Account</span>
            <div className="avatar">P</div>
          </div>
        </header>

        <section className="welcome-section">
          <div>
            <h2>Good morning!</h2>
            <p>Here's your baby's latest activity.</p>
          </div>

          <div className="status-badge">
            <span className="status-dot"></span>
            Monitoring Active
          </div>
        </section>

        <section className="status-grid">
          <StatusCard
            icon="◉"
            title="Face Visibility"
            value="Visible"
            detail="Camera detection active"
          />

          <StatusCard
            icon="☾"
            title="Sleep Position"
            value="Monitoring"
            detail="Awaiting AI analysis"
            tone="neutral"
          />

          <StatusCard
            icon="↗"
            title="Movement"
            value="Normal"
            detail="Sample data"
          />

          <StatusCard
            icon="♧"
            title="Notifications"
            value="0 Alerts"
            detail="No active alerts"
          />
        </section>

        <section className="content-grid">
          <CameraPanel />
          <ActivityPanel />
          <MovementChart />
          <NotificationPanel />
          <EventHistory />
          <ReportsPanel />
          <PerformancePanel />
        </section>
      </main>
    </div>
  )
}

export default App
