import { useState, useRef, useEffect } from 'react'

export function NotificationBell({ activePhaseName }) {
  const [open, setOpen] = useState(false)
  const [unread, setUnread] = useState(true)
  const menuRef = useRef(null)

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (menuRef.current && !menuRef.current.contains(e.target)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  const notifications = [
    {
      id: 1,
      title: 'Phase Transition Alert',
      desc: `Entering ${activePhaseName} Phase in ~36 hours. Workload auto-suggestions updated.`,
      time: '10m ago',
      unread: true
    },
    {
      id: 2,
      title: 'Calendar Optimization',
      desc: '3 high-stress meetings moved to high-empathy windows on Wednesday.',
      time: '2h ago',
      unread: false
    },
    {
      id: 3,
      title: 'Zero-Knowledge Audit Pass',
      desc: 'On-device telemetry check passed. 0 data leaks detected.',
      time: '1d ago',
      unread: false
    }
  ]

  const toggleOpen = () => {
    setOpen(!open)
    setUnread(false)
  }

  return (
    <div className="notif-wrapper" ref={menuRef}>
      <button className="notif-btn" onClick={toggleOpen} aria-label="Notifications">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
          <path d="M13.73 21a2 2 0 0 1-3.46 0" />
        </svg>
        {unread && <span className="notif-badge" />}
      </button>

      {open && (
        <div className="notif-dropdown">
          <div className="notif-header">
            <h4>Notifications</h4>
            <span className="notif-count">3 items</span>
          </div>
          <div className="notif-list">
            {notifications.map((item) => (
              <div key={item.id} className={`notif-item ${item.unread ? 'unread' : ''}`}>
                <div className="notif-item-title">{item.title}</div>
                <div className="notif-item-desc">{item.desc}</div>
                <div className="notif-item-time">{item.time}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
