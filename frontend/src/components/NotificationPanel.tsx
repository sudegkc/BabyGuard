
import { useState } from 'react'

type Notification = {
  id: number
  title: string
  description: string
  time: string
  severity: 'critical' | 'warning' | 'info'
}

const initialNotifications: Notification[] = [
  {
    id: 1,
    title: 'Face visibility lost',
    description: 'Baby face is not visible in the camera frame.',
    time: '10:42 PM',
    severity: 'critical',
  },
  {
    id: 2,
    title: 'Unusual movement detected',
    description: 'Movement level is above the normal sample range.',
    time: '10:35 PM',
    severity: 'warning',
  },
  {
    id: 3,
    title: 'Monitoring started',
    description: 'BabyGuard monitoring session initialized.',
    time: '10:00 PM',
    severity: 'info',
  },
]

function NotificationPanel() {
  const [notifications, setNotifications] = useState(initialNotifications)

  function dismissNotification(id: number) {
    setNotifications((current) =>
      current.filter((notification) => notification.id !== id)
    )
  }

  return (
    <div className="panel notification-panel">
      <div className="panel-heading">
        <h3>Recent Notifications</h3>
        <span className="notification-count">
          {notifications.length} alerts
        </span>
      </div>

      {notifications.length === 0 ? (
        <p className="empty-notifications">No notifications remaining.</p>
      ) : (
        notifications.map((notification) => (
          <div className="notification-item" key={notification.id}>
            <div className={`severity-indicator ${notification.severity}`} />

            <div className="notification-content">
              <div className="notification-title">
                <strong>{notification.title}</strong>
                <span className={`severity-label ${notification.severity}`}>
                  {notification.severity}
                </span>
              </div>

              <p>{notification.description}</p>
              <small>{notification.time}</small>
            </div>

            <button
              className="dismiss-button"
              onClick={() => dismissNotification(notification.id)}
            >
              Dismiss
            </button>
          </div>
        ))
      )}
    </div>
  )
}

export default NotificationPanel
