import { useEffect, useState } from 'react'

export function LoadingScreen({ onFinished }) {
  const [fading, setFading] = useState(false)

  useEffect(() => {
    const timer = setTimeout(() => {
      setFading(true)
      setTimeout(() => {
        onFinished?.()
      }, 600)
    }, 1200)

    return () => clearTimeout(timer)
  }, [onFinished])

  return (
    <div className={`loading-screen ${fading ? 'fade-out' : ''}`}>
      <div className="loading-content">
        <div className="loading-logo">
          <svg viewBox="0 0 64 64" width="64" height="64">
            <defs>
              <linearGradient id="load-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#e91e8c" />
                <stop offset="50%" stopColor="#a855f7" />
                <stop offset="100%" stopColor="#22d3ee" />
              </linearGradient>
            </defs>
            <circle cx="32" cy="32" r="28" fill="none" stroke="url(#load-grad)" strokeWidth="3" className="loading-ring" />
            <path d="M32 12 C20 20, 16 32, 32 52 C48 32, 44 20, 32 12Z" fill="url(#load-grad)" opacity="0.85" />
            <circle cx="32" cy="28" r="5" fill="#fff" opacity="0.95" />
          </svg>
        </div>
        <div className="loading-text">
          <span>Femora<span className="gradient-text">AI</span></span>
        </div>
        <div className="loading-sub">Initialising Neurochemical Digital Twin...</div>
      </div>
    </div>
  )
}
