
function Sidebar() {
  const menuItems = [
    'Dashboard',
    'Live Camera',
    'Activity',
    'Notifications',
    'Event History',
    'Reports',
  ]

  return (
    <aside className="sidebar">
      <h2 className="logo">BabyGuard<span>.</span></h2>
      <p className="menu-label">MENU</p>

      <nav>
        {menuItems.map((item, index) => (
          <a
            href="#"
            key={item}
            className={`nav-item ${index === 0 ? 'active' : ''}`}
          >
            {item}
          </a>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <p>BabyGuard v1.0</p>
      </div>
    </aside>
  )
}

export default Sidebar
