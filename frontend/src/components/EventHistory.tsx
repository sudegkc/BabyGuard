
type Event = {
  id: number
  time: string
  event: string
  description: string
  status: string
}

const events: Event[] = [
  {
    id: 1,
    time: '10:42 PM',
    event: 'Face visibility lost',
    description: 'Face detection was interrupted',
    status: 'Critical',
  },
  {
    id: 2,
    time: '10:35 PM',
    event: 'Unusual movement',
    description: 'Movement level exceeded sample threshold',
    status: 'Warning',
  },
  {
    id: 3,
    time: '10:00 PM',
    event: 'Monitoring started',
    description: 'Monitoring session initialized',
    status: 'Info',
  },
  {
    id: 4,
    time: '09:45 PM',
    event: 'Camera connected',
    description: 'Camera connection established',
    status: 'Success',
  },
]

function EventHistory() {
  return (
    <div className="panel event-panel">
      <div className="panel-heading">
        <h3>Event History</h3>
        <span>Recent events</span>
      </div>

      <div className="event-table">
        <div className="event-row event-header">
          <span>Time</span>
          <span>Event</span>
          <span>Description</span>
          <span>Status</span>
        </div>

        {events.map((event) => (
          <div className="event-row" key={event.id}>
            <span>{event.time}</span>
            <strong>{event.event}</strong>
            <span>{event.description}</span>
            <span className={`event-status ${event.status.toLowerCase()}`}>
              {event.status}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

export default EventHistory
