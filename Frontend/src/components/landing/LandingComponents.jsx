import { useState } from 'react'

export { Hero } from './Hero'
export { Footer } from './Footer'

/* ─── Problem Section ─── */
export function Problem() {
  const problems = [
    {
      icon: '🧬',
      stat: '~28-Day',
      statLabel: 'Infradian Cycle',
      title: 'The Invisible Rhythm',
      description: 'Women navigate a ~28-day infradian rhythm shifting cognitive & energy capacity — enterprise systems don\'t account for it.',
      color: 'var(--accent-violet)'
    },
    {
      icon: '📉',
      stat: '30+',
      statLabel: 'Severe Symptoms',
      title: 'The Leaky Pipeline',
      description: 'Perimenopause triggers 30+ severe symptoms — pushing women out of executive roles at peak career moments.',
      color: 'var(--accent-rose)'
    },
    {
      icon: '🏥',
      stat: 'Peak-Career',
      statLabel: 'Attrition Point',
      title: 'The Medical Dismissal Gap',
      description: 'Struggles get written off as "stress" — no longitudinal, objective biological data exists to prove otherwise.',
      color: 'var(--accent-coral)'
    }
  ]

  return (
    <section className="section problem-section" id="problem">
      <div className="section-inner">
        <div className="section-header reveal">
          <span className="section-label">The Problem</span>
          <h2 className="section-title">Why This Matters</h2>
          <p className="section-subtitle">
            The corporate world is built on rhythms it refuses to see. Women's biological cycles directly 
            impact cognitive capacity — yet zero enterprise tools account for this.
          </p>
        </div>

        <div className="problem-grid">
          {problems.map((p, i) => (
            <div key={i} className={`glass-card problem-card tilt-card reveal reveal-delay-${i + 1}`}>
              <div className="problem-icon" style={{ color: p.color }}>{p.icon}</div>
              <div className="problem-stat-badge">
                <span className="problem-stat-value" style={{ color: p.color }}>{p.stat}</span>
                <span className="problem-stat-label">{p.statLabel}</span>
              </div>
              <h3 className="problem-title">{p.title}</h3>
              <p className="problem-desc">{p.description}</p>
              <div className="problem-line" style={{ background: p.color }} />
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

/* ─── Solution Section ─── */
export function Solution() {
  const pillars = [
    {
      icon: (
        <svg viewBox="0 0 48 48" width="48" height="48" fill="none">
          <circle cx="24" cy="24" r="20" stroke="var(--accent-rose)" strokeWidth="2" opacity="0.3" />
          <path d="M24 8c-8 6-12 14-4 20s20-2 12-12c-4-5-8-8-8-8z" fill="var(--accent-rose)" opacity="0.6" />
          <circle cx="24" cy="20" r="4" fill="#fff" opacity="0.9" />
        </svg>
      ),
      title: 'Predictive, Not Reactive',
      description: 'AI models anticipate your cognitive and energy patterns days in advance — stop reacting, start planning.'
    },
    {
      icon: (
        <svg viewBox="0 0 48 48" width="48" height="48" fill="none">
          <rect x="8" y="8" width="32" height="32" rx="8" stroke="var(--accent-violet)" strokeWidth="2" opacity="0.3" />
          <path d="M16 24c0-4.4 3.6-8 8-8s8 3.6 8 8-3.6 8-8 8" stroke="var(--accent-violet)" strokeWidth="2.5" strokeLinecap="round" />
          <circle cx="24" cy="24" r="3" fill="var(--accent-violet)" opacity="0.7" />
          <circle cx="16" cy="32" r="2" fill="var(--accent-violet)" opacity="0.5" />
        </svg>
      ),
      title: 'Personalized Baseline',
      description: 'Every woman\'s biology is unique. Femora builds a personal neuro-endocrine model that adapts to you over time.'
    },
    {
      icon: (
        <svg viewBox="0 0 48 48" width="48" height="48" fill="none">
          <path d="M24 6L6 16v16l18 10 18-10V16L24 6z" stroke="var(--accent-cyan)" strokeWidth="2" opacity="0.3" />
          <path d="M24 16l-10 6v8l10 6 10-6v-8l-10-6z" fill="var(--accent-cyan)" opacity="0.15" />
          <circle cx="24" cy="24" r="4" fill="var(--accent-cyan)" opacity="0.7" />
          <path d="M24 6v10M6 16l8 4M42 16l-8 4" stroke="var(--accent-cyan)" strokeWidth="1.5" opacity="0.4" />
        </svg>
      ),
      title: 'Private By Design',
      description: 'Zero-knowledge architecture ensures raw biological data never leaves your device. Enterprise gets labels, never data.'
    }
  ]

  return (
    <section className="section solution-section" id="solution">
      <div className="section-inner">
        <div className="section-header reveal">
          <span className="section-label">Our Solution</span>
          <h2 className="section-title">The Neurochemical Digital Twin</h2>
          <p className="section-subtitle">
            A privacy-first, AI-driven platform that transforms biological cycles 
            into a predictable performance asset — inspired by NASA's original digital twin concept.
          </p>
        </div>

        <div className="solution-timeline reveal">
          <div className="timeline-line" />
          <div className="timeline-item">
            <div className="timeline-dot" style={{ background: 'var(--accent-coral)' }} />
            <div className="timeline-label">Physical Asset Twin</div>
            <div className="timeline-era">NASA, 1960s</div>
          </div>
          <div className="timeline-item">
            <div className="timeline-dot" style={{ background: 'var(--accent-violet)' }} />
            <div className="timeline-label">Predictive Simulation</div>
            <div className="timeline-era">Engineering Core</div>
          </div>
          <div className="timeline-item active">
            <div className="timeline-dot" style={{ background: 'var(--accent-rose)' }}>
              <span className="timeline-pulse" />
            </div>
            <div className="timeline-label">Biological Twin</div>
            <div className="timeline-era">Femora, Today</div>
          </div>
        </div>

        <div className="pillars-grid">
          {pillars.map((p, i) => (
            <div key={i} className={`glass-card pillar-card tilt-card reveal reveal-delay-${i + 1}`}>
              <div className="pillar-icon">{p.icon}</div>
              <h3 className="pillar-title">{p.title}</h3>
              <p className="pillar-desc">{p.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

/* ─── Architecture Section ─── */
export function Architecture() {
  const layers = [
    {
      num: '01',
      title: 'Data Ingestion',
      description: 'HRV, sleep architecture, temperature, speed cadence',
      icon: '📡',
      color: '#22d3ee'
    },
    {
      num: '02',
      title: 'Local AI Modeling',
      description: 'On-device neuro-endocrine baseline engine',
      icon: '🧠',
      color: '#a855f7'
    },
    {
      num: '03',
      title: 'Zero-Knowledge Layer',
      description: 'Raw data never leaves the device',
      icon: '🔒',
      color: '#e91e8c'
    },
    {
      num: '04',
      title: 'Actionable Output',
      description: 'Enterprise tools get labels only, e.g. "Deep Focus"',
      icon: '⚡',
      color: '#34d399'
    }
  ]

  return (
    <section className="section architecture-section" id="architecture">
      <div className="section-inner">
        <div className="section-header reveal">
          <span className="section-label">Architecture</span>
          <h2 className="section-title">From Signal to Insight</h2>
          <p className="section-subtitle">
            From raw biometric signal to boardroom-ready insight — a four-layer system 
            that's private-by-construction, not private-by-policy.
          </p>
        </div>

        <div className="arch-pipeline">
          {layers.map((l, i) => (
            <div key={i} className="arch-stage-wrapper">
              <div className={`glass-card arch-card tilt-card reveal reveal-delay-${i + 1}`}>
                <div className="arch-num" style={{ color: l.color }}>{l.num}</div>
                <div className="arch-icon">{l.icon}</div>
                <h3 className="arch-title">{l.title}</h3>
                <p className="arch-desc">{l.description}</p>
                <div className="arch-glow" style={{ background: l.color }} />
              </div>
              {i < layers.length - 1 && (
                <div className="arch-connector">
                  <svg width="40" height="24" viewBox="0 0 40 24" fill="none">
                    <path d="M0 12h32M28 6l6 6-6 6" stroke={l.color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" opacity="0.5"/>
                  </svg>
                </div>
              )}
            </div>
          ))}
        </div>

        <div className="arch-privacy-banner reveal">
          <div className="privacy-icon">🛡️</div>
          <p>
            <strong>Privacy boundary:</strong> Enterprise integrations receive outputs only — never raw health data.
            Every stage runs on-device by default.
          </p>
        </div>
      </div>
    </section>
  )
}

/* ─── Features Section ─── */
export function Features() {
  const [activeFeature, setActiveFeature] = useState(0)

  const features = [
    {
      tag: 'Engine 01',
      title: 'Cognitive Dynamic Load Scheduling',
      description: 'Integrates with calendar & team-chat tools to map enterprise tasks to optimal hormonal windows — negotiations during high-empathy phases, deep work during peak cognitive days.',
      steps: ['Signal Capture', 'Baseline Modeling', 'Pattern Inference', 'Contextual Output'],
      color: 'var(--accent-violet)',
      visual: (
        <div className="feature-visual-schedule">
          <div className="schedule-grid">
            {['Mon', 'Tue', 'Wed', 'Thu', 'Fri'].map((day, i) => (
              <div key={day} className="schedule-col">
                <div className="schedule-day">{day}</div>
                {[
                  { label: 'Deep Focus', type: 'focus', height: i < 2 ? '60%' : '30%' },
                  { label: 'Creative', type: 'creative', height: i === 2 ? '50%' : '20%' },
                  { label: 'Collaborative', type: 'collab', height: i > 2 ? '55%' : '25%' },
                ].map((block, j) => (
                  <div
                    key={j}
                    className={`schedule-block schedule-${block.type}`}
                    style={{ height: block.height }}
                  >
                    <span>{block.label}</span>
                  </div>
                ))}
              </div>
            ))}
          </div>
        </div>
      )
    },
    {
      tag: 'Engine 02',
      title: 'Perimenopause Predictor',
      description: 'Flags early perimenopause years before clinical detection by tracking longitudinal biomarker trends — HRV, sleep architecture, and subtle speech variations.',
      steps: ['Signal Capture', 'Baseline Modeling', 'Pattern Inference', 'Contextual Output'],
      color: 'var(--accent-rose)',
      visual: (
        <div className="feature-visual-predictor">
          <div className="predictor-chart">
            <svg viewBox="0 0 400 200" className="predictor-svg">
              <defs>
                <linearGradient id="line-grad" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stopColor="#e91e8c" />
                  <stop offset="100%" stopColor="#ff6b6b" />
                </linearGradient>
                <linearGradient id="area-grad" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stopColor="#e91e8c" stopOpacity="0.3" />
                  <stop offset="100%" stopColor="#e91e8c" stopOpacity="0" />
                </linearGradient>
              </defs>
              <path d="M0 180 Q50 160, 80 140 T160 120 T240 90 T320 60 T400 30" stroke="url(#line-grad)" strokeWidth="3" fill="none" className="predictor-line"/>
              <path d="M0 180 Q50 160, 80 140 T160 120 T240 90 T320 60 T400 30 L400 200 L0 200Z" fill="url(#area-grad)" className="predictor-area"/>
              {[80, 160, 240, 320].map((x, i) => (
                <circle key={i} cx={x} cy={[140, 120, 90, 60][i]} r="5" fill="#e91e8c" className="predictor-dot" style={{ animationDelay: `${i * 0.3}s` }}/>
              ))}
            </svg>
            <div className="predictor-labels">
              <span>HRV Trend</span>
              <span>Sleep Quality</span>
              <span>Speed Cadence</span>
              <span>Early Detection</span>
            </div>
          </div>
        </div>
      )
    }
  ]

  return (
    <section className="section features-section" id="features">
      <div className="section-inner">
        <div className="section-header reveal">
          <span className="section-label">Technical Approach</span>
          <h2 className="section-title">Two Flagship Engines</h2>
          <p className="section-subtitle">
            Built on the same personalized baseline — two inference engines that transform 
            biological signals into actionable intelligence.
          </p>
        </div>

        <div className="feature-tabs reveal">
          {features.map((f, i) => (
            <button
              key={i}
              className={`feature-tab ${activeFeature === i ? 'active' : ''}`}
              onClick={() => setActiveFeature(i)}
              style={{ '--tab-color': f.color }}
            >
              <span className="tab-tag">{f.tag}</span>
              <span className="tab-title">{f.title}</span>
            </button>
          ))}
        </div>

        <div className="feature-detail reveal">
          <div className="feature-info">
            <h3 className="feature-detail-title" style={{ color: features[activeFeature].color }}>
              {features[activeFeature].title}
            </h3>
            <p className="feature-detail-desc">{features[activeFeature].description}</p>
            <div className="feature-steps">
              {features[activeFeature].steps.map((step, i) => (
                <div key={i} className="feature-step">
                  <div className="step-num" style={{ background: features[activeFeature].color }}>{i + 1}</div>
                  <span>{step}</span>
                  {i < features[activeFeature].steps.length - 1 && <div className="step-arrow">→</div>}
                </div>
              ))}
            </div>
          </div>
          <div className="feature-visual">
            {features[activeFeature].visual}
          </div>
        </div>
      </div>
    </section>
  )
}

/* ─── Comparison Section ─── */
export function Comparison() {
  const rows = [
    { feature: 'Health Tracking', traditional: 'Reactive symptom logging', femora: 'Predictive neuro-endocrine modeling' },
    { feature: 'Integration', traditional: 'Isolated ecosystem', femora: 'Enterprise-grade calendar & chat integration' },
    { feature: 'Privacy', traditional: 'Low privacy controls', femora: 'Decentralized, zero-knowledge architecture' },
  ]

  return (
    <section className="section comparison-section" id="comparison">
      <div className="section-inner">
        <div className="section-header reveal">
          <span className="section-label">Why Femora</span>
          <h2 className="section-title">A Blue Ocean Opportunity</h2>
          <p className="section-subtitle">
            The corporate menopause & perimenopause support market remains massively untapped — 
            a blue ocean for first-movers.
          </p>
        </div>

        <div className="comparison-table reveal">
          <div className="comparison-header">
            <div className="comp-col comp-feature">Feature / USP</div>
            <div className="comp-col comp-traditional">Traditional Apps</div>
            <div className="comp-col comp-femora">Project Femora</div>
          </div>
          {rows.map((row, i) => (
            <div key={i} className={`comparison-row reveal reveal-delay-${i + 1}`}>
              <div className="comp-col comp-feature">{row.feature}</div>
              <div className="comp-col comp-traditional">
                <span className="comp-x">✕</span>
                {row.traditional}
              </div>
              <div className="comp-col comp-femora">
                <span className="comp-check">✓</span>
                {row.femora}
              </div>
            </div>
          ))}
        </div>

        <div className="roadmap reveal">
          <div className="roadmap-item">
            <div className="roadmap-num">1</div>
            <div className="roadmap-content">
              <h4>MVP & Pilot Cohort</h4>
              <p>Initial validated prototype with early adopters</p>
            </div>
          </div>
          <div className="roadmap-connector" />
          <div className="roadmap-item">
            <div className="roadmap-num">2</div>
            <div className="roadmap-content">
              <h4>Enterprise Pilots</h4>
              <p>Corporate partnerships and integration testing</p>
            </div>
          </div>
          <div className="roadmap-connector" />
          <div className="roadmap-item active">
            <div className="roadmap-num">3</div>
            <div className="roadmap-content">
              <h4>Global Compliance Scale</h4>
              <p>Worldwide rollout with regulatory compliance</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
