import { useState, useEffect } from 'react'
import { useAnimatedNumber } from '../../hooks/useAnimatedNumber'
import { Sparkline } from './Sparkline'
import { InsightsPanel } from './InsightsPanel'
import { NotificationBell } from './NotificationBell'
import { PrivacyInspectorModal } from './PrivacyInspectorModal'
import { SettingsPanel } from './SettingsPanel'
import { PeriodHistoryModule } from './PeriodHistoryModule'
import { downloadICS } from '../../utils/icsExport'
import { MLPredictorPanel } from './MLPredictorPanel'

/* ─── Cycle Phase Data ─── */
const PHASES = [
  { name: 'Menstrual', days: '1-5', color: '#e91e8c', icon: '🌙', desc: 'Rest & Reflect', energy: 30, focus: 40, creativity: 60 },
  { name: 'Follicular', days: '6-13', color: '#a855f7', icon: '🌱', desc: 'Rising Energy', energy: 70, focus: 75, creativity: 85 },
  { name: 'Ovulation', days: '14-16', color: '#ffd700', icon: '☀️', desc: 'Peak Performance', energy: 95, focus: 90, creativity: 70 },
  { name: 'Luteal', days: '17-28', color: '#34d399', icon: '🍂', desc: 'Wind Down', energy: 55, focus: 65, creativity: 50 },
]

/* ─── Cycle Wheel SVG ─── */
function CycleWheel({ activePhase, onPhaseClick }) {
  const radius = 120
  const cx = 150
  const cy = 150
  const gapDeg = 3
  const totalGap = gapDeg * 4
  const available = 360 - totalGap
  const arcLengths = [5, 8, 3, 12]
  const total = arcLengths.reduce((a, b) => a + b, 0)

  let currentAngle = -90

  const arcs = PHASES.map((phase, i) => {
    const sweep = (arcLengths[i] / total) * available
    const startAngle = currentAngle
    const endAngle = currentAngle + sweep
    currentAngle = endAngle + gapDeg

    const startRad = (startAngle * Math.PI) / 180
    const endRad = (endAngle * Math.PI) / 180
    const x1 = cx + radius * Math.cos(startRad)
    const y1 = cy + radius * Math.sin(startRad)
    const x2 = cx + radius * Math.cos(endRad)
    const y2 = cy + radius * Math.sin(endRad)
    const largeArc = sweep > 180 ? 1 : 0

    return {
      path: `M ${x1} ${y1} A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2}`,
      phase,
      isActive: i === activePhase
    }
  })

  return (
    <div className="cycle-wheel-container">
      <svg viewBox="0 0 300 300" className="cycle-wheel-svg" role="region" aria-label="Infradian Cycle Wheel">
        {arcs.map((arc, i) => (
          <g
            key={i}
            onClick={() => onPhaseClick(i)}
            onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && onPhaseClick(i)}
            tabIndex={0}
            role="button"
            aria-label={`${arc.phase.name} Phase, Day ${arc.phase.days}`}
            style={{ cursor: 'pointer', outline: 'none' }}
          >
            <path
              d={arc.path}
              stroke={arc.phase.color}
              strokeWidth={arc.isActive ? 14 : 8}
              fill="none"
              strokeLinecap="round"
              opacity={arc.isActive ? 1 : 0.4}
              className="cycle-arc"
            />
          </g>
        ))}
        <circle cx={cx} cy={cy} r="60" fill="rgba(255,255,255,0.03)" stroke="rgba(255,255,255,0.06)" strokeWidth="1" />
        <text x={cx} y={cy - 12} textAnchor="middle" fill={PHASES[activePhase].color} fontSize="28" className="cycle-center-icon">
          {PHASES[activePhase].icon}
        </text>
        <text x={cx} y={cy + 12} textAnchor="middle" fill="var(--text-primary)" fontSize="13" fontWeight="600" fontFamily="var(--font-heading)">
          {PHASES[activePhase].name}
        </text>
        <text x={cx} y={cy + 28} textAnchor="middle" fill="var(--text-muted)" fontSize="10" fontFamily="var(--font-body)">
          Day {PHASES[activePhase].days}
        </text>
      </svg>
    </div>
  )
}

/* ─── Animated Gauge Component ─── */
function GaugeCard({ label, value, unit, icon, color, trend, sparkData, displayValue }) {
  const animatedVal = useAnimatedNumber(value, 600)
  const circumference = 2 * Math.PI * 36
  const offset = circumference - (animatedVal / 100) * circumference

  return (
    <div className="glass-card gauge-card tilt-card">
      <div className="gauge-header">
        <span className="gauge-icon">{icon}</span>
        <span className="gauge-label">{label}</span>
        <span className={`gauge-trend ${trend >= 0 ? 'up' : 'down'}`}>
          {trend >= 0 ? '↑' : '↓'} {Math.abs(trend)}%
        </span>
      </div>
      <div className="gauge-visual">
        <svg viewBox="0 0 80 80" className="gauge-svg">
          <circle cx="40" cy="40" r="36" fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="6" />
          <circle
            cx="40" cy="40" r="36" fill="none"
            stroke={color}
            strokeWidth="6"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            transform="rotate(-90 40 40)"
            className="gauge-progress"
          />
          <text x="40" y="37" textAnchor="middle" fill="var(--text-primary)" fontSize="16" fontWeight="700" fontFamily="var(--font-heading)">
            {displayValue !== undefined ? displayValue : (unit === 'bpm' || unit === '°F' || unit === 'ms' ? Math.round(animatedVal * (unit === '°F' ? 0.987 : 1.5) + (unit === '°F' ? 97 : unit === 'bpm' ? 50 : 20)) : animatedVal)}
          </text>
          <text x="40" y="50" textAnchor="middle" fill="var(--text-muted)" fontSize="9" fontFamily="var(--font-body)">
            {unit}
          </text>
        </svg>
      </div>
      <div className="gauge-footer">
        <span className="sparkline-label">7-day trend</span>
        <Sparkline data={sparkData} color={color} />
      </div>
    </div>
  )
}

/* ─── Cognitive Heatmap ─── */
function CognitiveHeatmap({ activePhase }) {
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
  const timeSlots = ['9 AM', '11 AM', '1 PM', '3 PM', '5 PM']

  const heatmapData = [
    [
      [30, 40, 25, 35, 20],
      [45, 55, 40, 50, 35],
      [35, 45, 30, 40, 25],
      [50, 60, 45, 55, 40],
      [40, 50, 35, 45, 30],
    ],
    [
      [60, 70, 55, 65, 50],
      [75, 85, 70, 80, 65],
      [65, 75, 60, 70, 55],
      [80, 90, 75, 85, 70],
      [70, 80, 65, 75, 60],
    ],
    [
      [85, 95, 80, 90, 75],
      [90, 98, 85, 95, 80],
      [80, 90, 75, 85, 70],
      [95, 100, 90, 98, 85],
      [85, 95, 80, 90, 75],
    ],
    [
      [50, 60, 45, 55, 40],
      [65, 75, 60, 70, 55],
      [55, 65, 50, 60, 45],
      [70, 80, 65, 75, 60],
      [60, 70, 55, 65, 50],
    ],
  ]

  const getColor = (value) => {
    if (value >= 85) return 'var(--accent-gold)'
    if (value >= 70) return 'var(--accent-violet)'
    if (value >= 50) return 'var(--accent-cyan)'
    return 'var(--accent-rose)'
  }

  const getLabel = (value) => {
    if (value >= 85) return 'Peak'
    if (value >= 70) return 'Focus'
    if (value >= 50) return 'Creative'
    return 'Rest'
  }

  return (
    <div className="glass-card heatmap-card">
      <div className="heatmap-header">
        <h3>Cognitive Capacity Map</h3>
        <div className="heatmap-legend">
          <span className="legend-item"><span className="legend-dot" style={{ background: 'var(--accent-gold)' }} /> Peak</span>
          <span className="legend-item"><span className="legend-dot" style={{ background: 'var(--accent-violet)' }} /> Focus</span>
          <span className="legend-item"><span className="legend-dot" style={{ background: 'var(--accent-cyan)' }} /> Creative</span>
          <span className="legend-item"><span className="legend-dot" style={{ background: 'var(--accent-rose)' }} /> Rest</span>
        </div>
      </div>
      <div className="heatmap-grid">
        <div className="heatmap-times">
          {timeSlots.map(t => <div key={t} className="heatmap-time">{t}</div>)}
        </div>
        <div className="heatmap-body">
          <div className="heatmap-days">
            {days.map(d => <div key={d} className="heatmap-day">{d}</div>)}
          </div>
          <div className="heatmap-cells">
            {timeSlots.map((_, ti) => (
              <div key={ti} className="heatmap-row">
                {days.map((_, di) => {
                  const val = heatmapData[activePhase][di][ti]
                  return (
                    <div
                      key={di}
                      className="heatmap-cell"
                      style={{
                        background: getColor(val),
                        opacity: val / 100 * 0.6 + 0.2,
                      }}
                      title={`${getLabel(val)} (${val}%)`}
                    >
                      <span className="cell-value">{val}</span>
                    </div>
                  )
                })}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

/* ─── Smart Schedule ─── */
function SmartSchedule({ activePhase }) {
  const [downloaded, setDownloaded] = useState(false)

  const schedules = [
    [
      { time: '9:00 AM', task: 'Journaling & Planning', type: 'rest', label: 'Low Stress' },
      { time: '10:30 AM', task: 'Review Documents', type: 'creative', label: 'Light Work' },
      { time: '1:00 PM', task: 'Team Sync (Listen Mode)', type: 'collab', label: 'Collaborative' },
      { time: '3:00 PM', task: 'Creative Brainstorm', type: 'creative', label: 'Creative' },
    ],
    [
      { time: '9:00 AM', task: 'Strategic Planning', type: 'focus', label: 'Deep Focus' },
      { time: '10:30 AM', task: 'Code Review & Architecture', type: 'focus', label: 'Deep Focus' },
      { time: '1:00 PM', task: 'Team Brainstorm Session', type: 'creative', label: 'Creative Peak' },
      { time: '3:00 PM', task: 'New Initiative Proposals', type: 'collab', label: 'High Energy' },
    ],
    [
      { time: '9:00 AM', task: 'Client Negotiation', type: 'collab', label: 'Peak Empathy' },
      { time: '10:30 AM', task: 'Stakeholder Presentation', type: 'collab', label: 'Peak Communication' },
      { time: '1:00 PM', task: 'Cross-Team Leadership', type: 'collab', label: 'High Influence' },
      { time: '3:00 PM', task: 'Mentoring Sessions', type: 'creative', label: 'Supportive' },
    ],
    [
      { time: '9:00 AM', task: 'Data Analysis & Reports', type: 'focus', label: 'Detail-Oriented' },
      { time: '10:30 AM', task: 'Documentation Sprint', type: 'focus', label: 'Structured' },
      { time: '1:00 PM', task: 'Process Optimization', type: 'creative', label: 'Analytical' },
      { time: '3:00 PM', task: 'Wrap-up & Delegation', type: 'rest', label: 'Wind Down' },
    ],
  ]

  const typeColors = {
    focus: 'var(--accent-violet)',
    creative: 'var(--accent-cyan)',
    collab: 'var(--accent-gold)',
    rest: 'var(--accent-rose)',
  }

  const handleExport = () => {
    downloadICS(PHASES[activePhase].name, schedules[activePhase])
    setDownloaded(true)
    setTimeout(() => setDownloaded(false), 2500)
  }

  return (
    <div className="glass-card schedule-card">
      <div className="schedule-header">
        <div>
          <h3>Smart Schedule</h3>
          <span className="schedule-phase" style={{ color: PHASES[activePhase].color }}>
            {PHASES[activePhase].icon} {PHASES[activePhase].name} Phase Focus
          </span>
        </div>
        <button className="btn-sm-primary schedule-export-btn" onClick={handleExport}>
          {downloaded ? '✓ iCal Exported' : '📅 Export .ics'}
        </button>
      </div>
      <div className="schedule-items">
        {schedules[activePhase].map((item, i) => (
          <div key={i} className="schedule-item" style={{ '--item-color': typeColors[item.type] }}>
            <div className="schedule-time">{item.time}</div>
            <div className="schedule-dot" style={{ background: typeColors[item.type] }} />
            <div className="schedule-info">
              <div className="schedule-task">{item.task}</div>
              <div className="schedule-label" style={{ color: typeColors[item.type] }}>{item.label}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

/* ─── Main Dashboard Component ─── */
export default function Dashboard() {
  const [activePhase, setActivePhase] = useState(1)
  const [activeNav, setActiveNav] = useState('overview')
  const [isPrivacyModalOpen, setIsPrivacyModalOpen] = useState(false)
  const [baselineData, setBaselineData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    let active = true
    fetch('http://127.0.0.1:8000/api/v1/users/ojaswini/baseline')
      .then(res => {
        if (!res.ok) throw new Error('Failed to load baseline metrics')
        return res.json()
      })
      .then(resData => {
        if (active) {
          setBaselineData(resData)
          setLoading(false)

          // Map cycle phase string to the target PHASES index
          const phaseStr = resData.current_cycle?.phase
          if (phaseStr) {
            const phaseMap = {
              menstrual: 0,
              follicular: 1,
              ovulatory: 2,
              luteal: 3
            }
            const mappedIndex = phaseMap[phaseStr]
            if (mappedIndex !== undefined) {
              setActivePhase(mappedIndex)
            }
          }
        }
      })
      .catch(err => {
        console.error('Error fetching baseline:', err)
        if (active) {
          setError(err.message)
          setLoading(false)
        }
      })
    return () => {
      active = false
    }
  }, [])

  const getMetricData = (metricKey, fallbackValue, fallbackSparkData, parser = (v) => v) => {
    if (!baselineData || !baselineData.baseline?.metrics?.[metricKey]) {
      return { value: fallbackValue, sparkData: fallbackSparkData, displayValue: undefined, trend: 0 }
    }
    const metricObj = baselineData.baseline.metrics[metricKey]
    const points = metricObj.points || []
    if (points.length === 0) {
      return { value: fallbackValue, sparkData: fallbackSparkData, displayValue: undefined, trend: 0 }
    }
    const latestRaw = points[points.length - 1].raw_value
    const parsedValue = parser(latestRaw)
    const sparkPoints = points.slice(-7).map(pt => parser(pt.raw_value))

    let trend = 0
    if (points.length >= 2) {
      const prevRaw = points[points.length - 2].raw_value
      if (prevRaw > 0) {
        trend = Math.round(((latestRaw - prevRaw) / prevRaw) * 100)
      }
    }

    let pctValue = latestRaw
    if (metricKey === 'sleep_hours') {
      pctValue = (latestRaw / 12) * 100
    } else if (metricKey === 'temp_trough_c') {
      const tempF = (latestRaw * 9 / 5) + 32
      pctValue = ((tempF - 95) / 5) * 100
    } else if (metricKey === 'speech_cadence_wpm') {
      pctValue = (latestRaw / 200) * 100
    } else if (metricKey === 'hrv_rmssd') {
      pctValue = (latestRaw / 100) * 100
    }
    pctValue = Math.max(0, Math.min(100, pctValue))

    return {
      value: pctValue,
      sparkData: sparkPoints,
      displayValue: parsedValue,
      trend: trend
    }
  }

  const hrvData = getMetricData('hrv_rmssd', PHASES[activePhase].focus, [42, 45, 52, 58, 65, 68, PHASES[activePhase].focus], v => Math.round(v))
  const sleepData = getMetricData('sleep_hours', PHASES[activePhase].energy, [60, 65, 62, 70, 78, 82, PHASES[activePhase].energy], v => Number(v.toFixed(1)))
  const tempData = getMetricData('temp_trough_c', PHASES[activePhase].creativity, [97.8, 98.1, 98.0, 98.4, 98.6, 98.5, 98.2], v => Number(((v * 9 / 5) + 32).toFixed(1)))
  const speechData = getMetricData('speech_cadence_wpm', PHASES[activePhase].energy, [120, 125, 130, 138, 145, 142, 148], v => Math.round(v))

  const energyAnim = useAnimatedNumber(PHASES[activePhase].energy, 600)
  const focusAnim = useAnimatedNumber(PHASES[activePhase].focus, 600)
  const creativityAnim = useAnimatedNumber(PHASES[activePhase].creativity, 600)

  const biomarkers = [
    { label: 'Heart Rate Variability', value: hrvData.value, unit: 'ms', icon: '💓', color: '#e91e8c', trend: hrvData.trend, sparkData: hrvData.sparkData, displayValue: hrvData.displayValue },
    { label: 'Sleep Quality', value: sleepData.value, unit: 'hrs', icon: '😴', color: '#a855f7', trend: sleepData.trend, sparkData: sleepData.sparkData, displayValue: sleepData.displayValue },
    { label: 'Core Temperature', value: tempData.value, unit: '°F', icon: '🌡️', color: '#22d3ee', trend: tempData.trend, sparkData: tempData.sparkData, displayValue: tempData.displayValue },
    { label: 'Speed Cadence', value: speechData.value, unit: 'wpm', icon: '🗣️', color: '#34d399', trend: speechData.trend, sparkData: speechData.sparkData, displayValue: speechData.displayValue },
  ]

  return (
    <div className="dashboard" style={{ '--dash-glow-color': `${PHASES[activePhase].color}20` }}>
      {/* Desktop Sidebar */}
      <aside className="dash-sidebar desktop-only">
        <div className="sidebar-profile">
          <div className="profile-avatar">
            <span>O</span>
            <div className="avatar-ring" style={{ borderColor: PHASES[activePhase].color }} />
          </div>
          <div className="profile-info">
            <span className="profile-name">Ojaswini</span>
            <span className="profile-phase" style={{ color: PHASES[activePhase].color }}>
              {PHASES[activePhase].icon} {PHASES[activePhase].name}
            </span>
          </div>
        </div>

        <nav className="sidebar-nav">
          {[
            { id: 'overview', icon: '📊', label: 'Overview' },
            { id: 'history', icon: '🩸', label: 'Period History' },
            { id: 'cycle', icon: '🔄', label: 'Cycle Tracking' },
            { id: 'schedule', icon: '📅', label: 'Smart Schedule' },
            { id: 'insights', icon: '💡', label: 'AI Insights' },
            { id: 'predictions', icon: '🔮', label: 'ML Predictions' },
            { id: 'settings', icon: '⚙️', label: 'Settings' },
          ].map(item => (
            <button
              key={item.id}
              className={`sidebar-link ${activeNav === item.id ? 'active' : ''}`}
              onClick={() => setActiveNav(item.id)}
            >
              <span className="sidebar-icon">{item.icon}</span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-phase-indicator">
          <div className="phase-indicator-label">Current Phase</div>
          <div className="phase-indicator-bar">
            {PHASES.map((p, i) => (
              <div
                key={i}
                className={`phase-segment ${i === activePhase ? 'active' : ''}`}
                style={{ background: p.color, opacity: i === activePhase ? 1 : 0.2 }}
                onClick={() => setActivePhase(i)}
                title={p.name}
              />
            ))}
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="dash-main">
        <header className="dash-header">
          <div>
            <h1 className="dash-title">
              Good morning, <span className="gradient-text">Ojaswini</span>
            </h1>
            <p className="dash-subtitle">
              {PHASES[activePhase].desc} — Day {PHASES[activePhase].days.split('-')[0]} of your cycle
            </p>
          </div>

          <div className="dash-header-actions">
            <button className="dash-privacy-btn" onClick={() => setIsPrivacyModalOpen(true)} title="Inspect Zero-Knowledge Privacy Shield">
              <span>🛡️</span>
              <span className="desktop-only">ZK Shield</span>
            </button>

            <NotificationBell activePhaseName={PHASES[activePhase].name} />

            <div className="dash-header-badge" style={{ background: `${PHASES[activePhase].color}15`, borderColor: `${PHASES[activePhase].color}40` }}>
              <span style={{ color: PHASES[activePhase].color }}>{PHASES[activePhase].icon}</span>
              <span style={{ color: PHASES[activePhase].color }}>{PHASES[activePhase].name} Phase</span>
            </div>
          </div>
        </header>

        {activeNav === 'history' ? (
          <PeriodHistoryModule />
        ) : activeNav === 'settings' ? (
          <SettingsPanel
            activePhaseName={PHASES[activePhase].name}
            phaseColor={PHASES[activePhase].color}
            onOpenPrivacyInspector={() => setIsPrivacyModalOpen(true)}
          />
        ) : activeNav === 'predictions' ? (
          <MLPredictorPanel
            activePhaseName={PHASES[activePhase].name}
            phaseColor={PHASES[activePhase].color}
          />
        ) : (
          <div className="dash-grid">
            {/* Cycle Wheel */}
            {(activeNav === 'overview' || activeNav === 'cycle') && (
              <div className="dash-card-cycle">
                <div className="glass-card">
                  <h3 className="dash-card-title">Cycle Phase</h3>
                  <CycleWheel activePhase={activePhase} onPhaseClick={setActivePhase} />
                  <div className="phase-metrics">
                    <div className="phase-metric">
                      <span className="metric-label">Energy</span>
                      <div className="metric-bar">
                        <div className="metric-fill" style={{ width: `${energyAnim}%`, background: PHASES[activePhase].color }} />
                      </div>
                      <span className="metric-value">{energyAnim}%</span>
                    </div>
                    <div className="phase-metric">
                      <span className="metric-label">Focus</span>
                      <div className="metric-bar">
                        <div className="metric-fill" style={{ width: `${focusAnim}%`, background: 'var(--accent-violet)' }} />
                      </div>
                      <span className="metric-value">{focusAnim}%</span>
                    </div>
                    <div className="phase-metric">
                      <span className="metric-label">Creativity</span>
                      <div className="metric-bar">
                        <div className="metric-fill" style={{ width: `${creativityAnim}%`, background: 'var(--accent-cyan)' }} />
                      </div>
                      <span className="metric-value">{creativityAnim}%</span>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {/* Biomarker Gauges */}
            {(activeNav === 'overview' || activeNav === 'cycle' || activeNav === 'insights') && (
              <div className="dash-card-biomarkers">
                <h3 className="dash-card-title">Biomarkers</h3>
                <div className="biomarker-grid">
                  {biomarkers.map((b, i) => (
                    <GaugeCard key={i} {...b} />
                  ))}
                </div>
              </div>
            )}

            {/* AI Insights Panel */}
            {(activeNav === 'overview' || activeNav === 'insights') && (
              <div className="dash-card-insights">
                <InsightsPanel
                  activePhase={activePhase}
                  phaseColor={PHASES[activePhase].color}
                  onOpenPrivacyInspector={() => setIsPrivacyModalOpen(true)}
                />
              </div>
            )}

            {/* Cognitive Heatmap */}
            {(activeNav === 'overview' || activeNav === 'schedule') && (
              <div className="dash-card-heatmap">
                <CognitiveHeatmap activePhase={activePhase} />
              </div>
            )}

            {/* Smart Schedule */}
            {(activeNav === 'overview' || activeNav === 'schedule') && (
              <div className="dash-card-schedule">
                <SmartSchedule activePhase={activePhase} />
              </div>
            )}
          </div>
        )}
      </main>

      {/* Mobile Bottom Navigation Bar */}
      <nav className="mobile-bottom-nav mobile-only">
        {[
          { id: 'overview', icon: '📊', label: 'Overview' },
          { id: 'history', icon: '🩸', label: 'History' },
          { id: 'cycle', icon: '🔄', label: 'Cycle' },
          { id: 'schedule', icon: '📅', label: 'Schedule' },
          { id: 'insights', icon: '💡', label: 'Insights' },
          { id: 'predictions', icon: '🔮', label: 'ML Predict' },
          { id: 'settings', icon: '⚙️', label: 'Settings' },
        ].map(item => (
          <button
            key={item.id}
            className={`mobile-tab-btn ${activeNav === item.id ? 'active' : ''}`}
            onClick={() => setActiveNav(item.id)}
          >
            <span className="mobile-tab-icon">{item.icon}</span>
            <span className="mobile-tab-label">{item.label}</span>
          </button>
        ))}
      </nav>

      {/* Zero-Knowledge Privacy Inspector Modal */}
      <PrivacyInspectorModal
        isOpen={isPrivacyModalOpen}
        onClose={() => setIsPrivacyModalOpen(false)}
        activePhaseName={PHASES[activePhase].name}
      />
    </div>
  )
}
