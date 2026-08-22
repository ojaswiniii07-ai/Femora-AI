import { useState } from 'react'

export function Footer() {
  const [email, setEmail] = useState('')
  const [toast, setToast] = useState(false)
  const [error, setError] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    if (!email || !email.includes('@')) {
      setError(true)
      setTimeout(() => setError(false), 2500)
      return
    }
    setToast(true)
    setEmail('')
    setTimeout(() => setToast(false), 4000)
  }

  return (
    <footer className="footer-section">
      <div className="footer-cta reveal">
        <h2 className="footer-title">
          Ready to unlock your <span className="gradient-text">biological edge</span>?
        </h2>
        <p className="footer-subtitle">
          Join the waitlist for early access to the Neurochemical Digital Twin.
        </p>

        <form className="footer-form" onSubmit={handleSubmit}>
          <div className="footer-input-wrapper">
            <input
              type="email"
              placeholder="Enter your executive or enterprise email"
              className={`footer-input ${error ? 'error' : ''}`}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            {error && <span className="input-error-msg">Please enter a valid email address</span>}
          </div>
          <button type="submit" className="btn-primary btn-lg ripple-effect">
            <span>Join Waitlist</span>
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </button>
        </form>

        {toast && (
          <div className="waitlist-toast">
            <span className="toast-icon">✨</span>
            <span>You're on the priority waitlist! Check your inbox for confirmation.</span>
          </div>
        )}
      </div>

      <div className="footer-bottom">
        <div className="footer-brand">
          <span className="brand-text">Femora<span className="brand-ai">AI</span></span>
          <p>The Neurochemical Digital Twin</p>
        </div>
        <div className="footer-team">
          <p>Team Infinite Loop</p>
          <p className="footer-members">Ojaswini · Anany Pratyush · Prachi Batra · Sanyam Aggarwal</p>
        </div>
        <div className="footer-hack">
          <p>Built for</p>
          <p className="footer-hackname">♛ Hack-4-Crown</p>
        </div>
      </div>
    </footer>
  )
}
