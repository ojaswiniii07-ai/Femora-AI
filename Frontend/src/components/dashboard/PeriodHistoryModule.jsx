import { useState } from 'react'

const INITIAL_HISTORY = [
  {
    id: 1,
    startDate: '2026-08-01',
    endDate: '2026-08-05',
    cycleLength: 28,
    flow: 'Medium',
    symptoms: ['Mild Cramps', 'Moderate Fatigue'],
    notes: 'Ovulation peak matched predicted window on Day 14.'
  },
  {
    id: 2,
    startDate: '2026-07-04',
    endDate: '2026-07-09',
    cycleLength: 28,
    flow: 'Heavy',
    symptoms: ['Headache', 'High Focus in Follicular'],
    notes: 'High energy during mid-cycle negotiations.'
  },
  {
    id: 3,
    startDate: '2026-06-06',
    endDate: '2026-06-10',
    cycleLength: 29,
    flow: 'Medium',
    symptoms: ['Light Cramps', 'High Energy'],
    notes: 'Regular cycle baseline confirmed.'
  }
]

export function PeriodHistoryModule({ onUpdateActivePhase }) {
  const [history, setHistory] = useState(INITIAL_HISTORY)
  const [startDate, setStartDate] = useState(new Date().toISOString().split('T')[0])
  const [duration, setDuration] = useState(5)
  const [cycleLengthInput, setCycleLengthInput] = useState(28)
  const [flow, setFlow] = useState('Medium')
  const [selectedSymptoms, setSelectedSymptoms] = useState(['Cramps'])
  const [showLogForm, setShowLogForm] = useState(false)
  const [loggedSuccess, setLoggedSuccess] = useState(false)

  const availableSymptoms = [
    'Cramps', 'Headache', 'Fatigue', 'High Energy', 'Mood Elevation', 'Bloating', 'Deep Focus'
  ]

  const toggleSymptom = (sym) => {
    if (selectedSymptoms.includes(sym)) {
      setSelectedSymptoms(selectedSymptoms.filter(s => s !== sym))
    } else {
      setSelectedSymptoms([...selectedSymptoms, sym])
    }
  }

  const handleAddLog = (e) => {
    e.preventDefault()

    const start = new Date(startDate)
    const end = new Date(start)
    end.setDate(start.getDate() + (Number(duration) - 1))

    const newLog = {
      id: Date.now(),
      startDate,
      endDate: end.toISOString().split('T')[0],
      cycleLength: Number(cycleLengthInput),
      flow,
      symptoms: selectedSymptoms,
      notes: 'User logged cycle history entry.'
    }

    setHistory([newLog, ...history])
    setLoggedSuccess(true)
    setShowLogForm(false)

    setTimeout(() => setLoggedSuccess(false), 3000)
  }

  const handleDeleteLog = (id) => {
    setHistory(history.filter(h => h.id !== id))
  }

  // Predictive calculations based on history
  const latestLog = history[0] || INITIAL_HISTORY[0]
  const avgCycleLength = Math.round(
    history.reduce((acc, curr) => acc + curr.cycleLength, 0) / (history.length || 1)
  )

  const lastStart = new Date(latestLog.startDate)
  
  // Next Period Start
  const nextPeriodDate = new Date(lastStart)
  nextPeriodDate.setDate(lastStart.getDate() + avgCycleLength)

  // Next Ovulation Window (Days 14-16)
  const nextOvulationStart = new Date(lastStart)
  nextOvulationStart.setDate(lastStart.getDate() + 13)
  const nextOvulationEnd = new Date(lastStart)
  nextOvulationEnd.setDate(lastStart.getDate() + 15)

  // Next Follicular Focus Window (Days 6-13)
  const nextFollicularStart = new Date(lastStart)
  nextFollicularStart.setDate(lastStart.getDate() + 5)
  const nextFollicularEnd = new Date(lastStart)
  nextFollicularEnd.setDate(lastStart.getDate() + 12)

  // Cycle Variation Calculation
  const variations = history.map(h => h.cycleLength)
  const maxVar = Math.max(...variations) - Math.min(...variations)
  const regularityScore = Math.max(75, 100 - maxVar * 5)

  const formatDate = (d) => {
    return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
  }

  return (
    <div className="glass-card period-history-card">
      <div className="history-header">
        <div>
          <h3>🩸 Period History & Infradian Prediction Engine</h3>
          <p className="history-subtitle">Log past cycle dates to train your AI twin and forecast future peak cognitive windows</p>
        </div>
        <button className="btn-sm-primary" onClick={() => setShowLogForm(!showLogForm)}>
          {showLogForm ? '✕ Cancel' : '➕ Log New Cycle'}
        </button>
      </div>

      {loggedSuccess && (
        <div className="history-alert-success">
          ✅ New cycle log recorded! Predictions updated with latest baseline data.
        </div>
      )}

      {/* Log Form Modal / Drawer */}
      {showLogForm && (
        <form className="history-form-box" onSubmit={handleAddLog}>
          <h4>Record Cycle History Entry</h4>
          <div className="history-form-grid">
            <div className="history-field">
              <label>Period Start Date</label>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                required
                className="settings-input"
              />
            </div>
            <div className="history-field">
              <label>Period Duration (Days)</label>
              <input
                type="number"
                min="1"
                max="10"
                value={duration}
                onChange={(e) => setDuration(e.target.value)}
                required
                className="settings-input"
              />
            </div>
            <div className="history-field">
              <label>Cycle Length (Days)</label>
              <input
                type="number"
                min="20"
                max="45"
                value={cycleLengthInput}
                onChange={(e) => setCycleLengthInput(e.target.value)}
                required
                className="settings-input"
              />
            </div>
            <div className="history-field">
              <label>Flow Intensity</label>
              <select value={flow} onChange={(e) => setFlow(e.target.value)} className="settings-select">
                <option value="Light">Light</option>
                <option value="Medium">Medium</option>
                <option value="Heavy">Heavy</option>
              </select>
            </div>
          </div>

          <div className="history-field mt-3">
            <label>Symptoms & Biomarker Notes</label>
            <div className="symptom-tags-picker">
              {availableSymptoms.map(sym => (
                <button
                  type="button"
                  key={sym}
                  className={`symptom-chip ${selectedSymptoms.includes(sym) ? 'selected' : ''}`}
                  onClick={() => toggleSymptom(sym)}
                >
                  {selectedSymptoms.includes(sym) ? '✓ ' : '+ '}{sym}
                </button>
              ))}
            </div>
          </div>

          <div className="history-form-actions">
            <button type="submit" className="btn-sm-primary">Save Cycle Log</button>
            <button type="button" className="btn-sm-outline" onClick={() => setShowLogForm(false)}>Cancel</button>
          </div>
        </form>
      )}

      {/* AI Predictions & Examination Summary Cards */}
      <div className="predictions-grid">
        <div className="pred-card highlight-purple">
          <div className="pred-icon">🔮</div>
          <div className="pred-info">
            <span className="pred-label">Next Predicted Cycle Start</span>
            <span className="pred-value">{formatDate(nextPeriodDate)}</span>
            <span className="pred-sub">Based on {avgCycleLength}-day baseline</span>
          </div>
        </div>

        <div className="pred-card highlight-gold">
          <div className="pred-icon">☀️</div>
          <div className="pred-info">
            <span className="pred-label">Peak Ovulation Window</span>
            <span className="pred-value">{formatDate(nextOvulationStart)} - {formatDate(nextOvulationEnd)}</span>
            <span className="pred-sub">High Empathy & Verbal Fluency</span>
          </div>
        </div>

        <div className="pred-card highlight-cyan">
          <div className="pred-icon">🌱</div>
          <div className="pred-info">
            <span className="pred-label">Follicular Focus Window</span>
            <span className="pred-value">{formatDate(nextFollicularStart)} - {formatDate(nextFollicularEnd)}</span>
            <span className="pred-sub">Peak Mental Stamina & Architecture</span>
          </div>
        </div>

        <div className="pred-card highlight-green">
          <div className="pred-icon">📈</div>
          <div className="pred-info">
            <span className="pred-label">Cycle Regularity Score</span>
            <span className="pred-value">{regularityScore}% Regular</span>
            <span className="pred-sub">Variance: ±{maxVar} days across logs</span>
          </div>
        </div>
      </div>

      {/* Logged History List */}
      <div className="history-list-section">
        <h4 className="history-section-title">Logged Cycle History ({history.length} Cycles)</h4>
        <div className="history-cards-list">
          {history.map(item => (
            <div key={item.id} className="history-item-card">
              <div className="history-item-main">
                <div className="history-item-date">
                  <span className="date-icon">📅</span>
                  <div>
                    <strong>{item.startDate}</strong> to <strong>{item.endDate}</strong>
                    <span className="cycle-length-pill">{item.cycleLength} Days Cycle</span>
                  </div>
                </div>
                <div className="history-item-flow">
                  <span className="flow-label">Flow:</span>
                  <span className={`flow-badge ${item.flow.toLowerCase()}`}>{item.flow}</span>
                </div>
              </div>

              <div className="history-item-details">
                <div className="symptoms-list">
                  {item.symptoms.map((s, i) => (
                    <span key={i} className="symptom-tag">{s}</span>
                  ))}
                </div>
                {item.notes && <p className="history-notes">"{item.notes}"</p>}
              </div>

              <button
                className="btn-delete-log"
                onClick={() => handleDeleteLog(item.id)}
                title="Delete entry"
              >
                🗑️
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
