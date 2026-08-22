import { useState, useEffect } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'

export function Navbar() {
  const [scrolled, setScrolled] = useState(false)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const isDashboard = location.pathname === '/dashboard'

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 40)
    window.addEventListener('scroll', handleScroll)
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  // Close mobile drawer when route changes
  useEffect(() => {
    setMobileMenuOpen(false)
  }, [location.pathname])

  const scrollToSection = (id) => {
    setMobileMenuOpen(false)
    if (isDashboard) {
      navigate('/')
      setTimeout(() => {
        document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' })
      }, 150)
    } else {
      document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' })
    }
  }

  return (
    <nav className={`navbar ${scrolled ? 'scrolled' : ''}`}>
      <div className="navbar-inner">
        <Link to="/" className="nav-brand">
          <div className="brand-icon">
            <svg viewBox="0 0 32 32" width="32" height="32">
              <defs>
                <linearGradient id="brand-grad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#e91e8c" />
                  <stop offset="100%" stopColor="#a855f7" />
                </linearGradient>
              </defs>
              <circle cx="16" cy="16" r="14" fill="none" stroke="url(#brand-grad)" strokeWidth="2" />
              <path d="M16 6 C10 10, 8 16, 16 26 C24 16, 22 10, 16 6Z" fill="url(#brand-grad)" opacity="0.8" />
              <circle cx="16" cy="14" r="3" fill="#fff" opacity="0.9" />
            </svg>
          </div>
          <span className="brand-text">Femora<span className="brand-ai">AI</span></span>
        </Link>

        {!isDashboard && (
          <div className="nav-links desktop-only">
            <button onClick={() => scrollToSection('problem')} className="nav-link-btn">Problem</button>
            <button onClick={() => scrollToSection('solution')} className="nav-link-btn">Solution</button>
            <button onClick={() => scrollToSection('architecture')} className="nav-link-btn">Architecture</button>
            <button onClick={() => scrollToSection('features')} className="nav-link-btn">Features</button>
            <button onClick={() => scrollToSection('comparison')} className="nav-link-btn">Why Us</button>
          </div>
        )}

        <div className="nav-actions">
          {!isDashboard ? (
            <button className="btn-primary" onClick={() => navigate('/dashboard')}>
              <span>Open Dashboard</span>
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                <path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
          ) : (
            <button className="btn-outline" onClick={() => navigate('/')}>
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                <path d="M13 8H3M7 4L3 8l4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
              <span>Back to Home</span>
            </button>
          )}

          {/* Mobile Hamburger Toggle */}
          {!isDashboard && (
            <button
              className={`hamburger-btn ${mobileMenuOpen ? 'open' : ''}`}
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              aria-label="Toggle navigation menu"
            >
              <span className="hamburger-line" />
              <span className="hamburger-line" />
              <span className="hamburger-line" />
            </button>
          )}
        </div>
      </div>

      {/* Mobile Glassmorphism Drawer */}
      {!isDashboard && (
        <div className={`mobile-menu-drawer ${mobileMenuOpen ? 'open' : ''}`}>
          <button onClick={() => scrollToSection('problem')} className="mobile-nav-link">Problem</button>
          <button onClick={() => scrollToSection('solution')} className="mobile-nav-link">Solution</button>
          <button onClick={() => scrollToSection('architecture')} className="mobile-nav-link">Architecture</button>
          <button onClick={() => scrollToSection('features')} className="mobile-nav-link">Features</button>
          <button onClick={() => scrollToSection('comparison')} className="mobile-nav-link">Why Us</button>
          <div className="mobile-drawer-cta">
            <button className="btn-primary w-full" onClick={() => { setMobileMenuOpen(false); navigate('/dashboard'); }}>
              <span>Open Dashboard</span>
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                <path d="M3 8h10M9 4l4 4-4 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
              </svg>
            </button>
          </div>
        </div>
      )}
    </nav>
  )
}
