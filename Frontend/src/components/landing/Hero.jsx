import { useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'

/* ─── Optimized Particle Canvas ─── */
function ParticleCanvas() {
  const canvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    let animationId
    let particles = []
    let mouseX = -1000
    let mouseY = -1000

    const resize = () => {
      canvas.width = window.innerWidth
      canvas.height = window.innerHeight
    }
    resize()
    window.addEventListener('resize', resize)

    class Particle {
      constructor() {
        this.reset()
      }
      reset() {
        this.x = Math.random() * canvas.width
        this.y = Math.random() * canvas.height
        this.size = Math.random() * 2 + 0.6
        this.speedX = (Math.random() - 0.5) * 0.35
        this.speedY = (Math.random() - 0.5) * 0.35
        this.opacity = Math.random() * 0.4 + 0.1
        this.hue = Math.random() > 0.5 ? 320 : 270
      }
      update() {
        this.x += this.speedX
        this.y += this.speedY
        if (this.x < 0 || this.x > canvas.width) this.speedX *= -1
        if (this.y < 0 || this.y > canvas.height) this.speedY *= -1

        const dx = mouseX - this.x
        const dy = mouseY - this.y
        const dist = Math.sqrt(dx * dx + dy * dy)
        if (dist < 140) {
          this.x -= dx * 0.008
          this.y -= dy * 0.008
          this.opacity = Math.min(0.75, this.opacity + 0.02)
        } else {
          this.opacity = Math.max(0.1, this.opacity - 0.004)
        }
      }
      draw() {
        ctx.beginPath()
        ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2)
        ctx.fillStyle = `hsla(${this.hue}, 80%, 65%, ${this.opacity})`
        ctx.fill()
      }
    }

    const count = Math.min(90, Math.floor(window.innerWidth / 15))
    for (let i = 0; i < count; i++) particles.push(new Particle())

    const drawConnections = () => {
      for (let i = 0; i < particles.length; i++) {
        for (let j = i + 1; j < particles.length; j++) {
          const dx = particles[i].x - particles[j].x
          const dy = particles[i].y - particles[j].y
          const dist = Math.sqrt(dx * dx + dy * dy)
          if (dist < 110) {
            ctx.beginPath()
            ctx.moveTo(particles[i].x, particles[i].y)
            ctx.lineTo(particles[j].x, particles[j].y)
            ctx.strokeStyle = `hsla(300, 60%, 50%, ${0.07 * (1 - dist / 110)})`
            ctx.lineWidth = 0.5
            ctx.stroke()
          }
        }
      }
    }

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      particles.forEach(p => { p.update(); p.draw() })
      drawConnections()
      animationId = requestAnimationFrame(animate)
    }
    animate()

    const handleMouse = (e) => { mouseX = e.clientX; mouseY = e.clientY }
    window.addEventListener('mousemove', handleMouse)

    return () => {
      cancelAnimationFrame(animationId)
      window.removeEventListener('resize', resize)
      window.removeEventListener('mousemove', handleMouse)
    }
  }, [])

  return <canvas ref={canvasRef} className="particle-canvas" />
}

export function Hero() {
  const navigate = useNavigate()

  return (
    <section className="hero-section" id="hero">
      <ParticleCanvas />

      {/* Floating 3D Gradient Orb */}
      <div className="hero-orb-3d" />

      <div className="hero-glow hero-glow-1" />
      <div className="hero-glow hero-glow-2" />
      <div className="hero-glow hero-glow-3" />

      <div className="hero-content">
        <div className="hero-badge reveal">
          <span className="badge-dot" />
          <span>Neurochemical Digital Twin Technology</span>
        </div>

        <h1 className="hero-title reveal reveal-delay-1">
          Your Biology.
          <br />
          <span className="gradient-text">Your Superpower.</span>
        </h1>

        <p className="hero-subtitle reveal reveal-delay-2">
          Femora AI turns your biological rhythms into a predictable performance asset.
          Privacy-first. AI-driven. Enterprise-ready.
        </p>

        <div className="hero-actions reveal reveal-delay-3">
          <button className="btn-hero-primary ripple-effect" onClick={() => navigate('/dashboard')}>
            <span>Explore Dashboard</span>
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path d="M4 10h12M12 6l4 4-4 4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </button>
          <button className="btn-hero-secondary" onClick={() => document.getElementById('solution')?.scrollIntoView({ behavior: 'smooth' })}>
            <span>Learn More</span>
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
              <path d="M10 4v12M6 12l4 4 4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </button>
        </div>

        <div className="hero-stats reveal reveal-delay-4">
          <div className="hero-stat">
            <span className="hero-stat-value">30+</span>
            <span className="hero-stat-label">Severe Symptoms Tracked</span>
          </div>
          <div className="hero-stat-divider" />
          <div className="hero-stat">
            <span className="hero-stat-value">~28</span>
            <span className="hero-stat-label">Day Infradian Cycle</span>
          </div>
          <div className="hero-stat-divider" />
          <div className="hero-stat">
            <span className="hero-stat-value">100%</span>
            <span className="hero-stat-label">On-Device Privacy</span>
          </div>
        </div>
      </div>

      <div className="hero-scroll-indicator">
        <div className="scroll-line" />
        <span>Scroll to explore</span>
      </div>
    </section>
  )
}
