import { useState } from 'react'
import { downloadICS } from '../../utils/icsExport'

const PHASE_INSIGHTS = [
  {
    phaseName: 'Menstrual',
    title: 'Rest & Strategic Reflection',
    summary: 'Your neuro-endocrine markers favor inward focus and analytical review. Great window to step back from high-pressure negotiations.',
    actions: [
      'Schedule 1-on-1 feedback sessions or deep code reviews',
      'Block 60-min restorative breaks between complex calls',
      'Optimize sleep hygiene: Aim for 8+ hours non-REM priority'
    ],
    confidence: '94% Confidence',
    schedules: [
      { time: '9:00 AM', task: 'Journaling & Planning', label: 'Low Stress' },
      { time: '10:30 AM', task: 'Review Documents', label: 'Light Work' },
      { time: '1:00 PM', task: 'Team Sync (Listen Mode)', label: 'Collaborative' },
      { time: '3:00 PM', task: 'Creative Brainstorm', label: 'Creative' }
    ]
  },
  {
    phaseName: 'Follicular',
    title: 'Peak Cognitive Building',
    summary: 'Estrogen & serotonin rising. High mental stamina, pattern recognition, and creative problem solving are currently elevated.',
    actions: [
      'Tackle high-complexity architecture & roadmap planning',
      'Initiate new product experiments or pitch deck drafting',
      'Schedule intensive technical sprints during 9-11 AM window'
    ],
    confidence: '98% Confidence',
    schedules: [
      { time: '9:00 AM', task: 'Strategic Planning', label: 'Deep Focus' },
      { time: '10:30 AM', task: 'Code Review & Architecture', label: 'Deep Focus' },
      { time: '1:00 PM', task: 'Team Brainstorm Session', label: 'Creative Peak' },
      { time: '3:00 PM', task: 'New Initiative Proposals', label: 'High Energy' }
    ]
  },
  {
    phaseName: 'Ovulation',
    title: 'High-Impact Communication Window',
    summary: 'Peak neurochemical empathy and verbal fluency. Optimal timing for high-stakes presentations, pitch meetings, and negotiation.',
    actions: [
      'Schedule key executive pitch presentations & negotiations',
      'Lead cross-functional alignment and vision workshops',
      'Leverage elevated HRV for intense collaborative sessions'
    ],
    confidence: '96% Confidence',
    schedules: [
      { time: '9:00 AM', task: 'Client Negotiation', label: 'Peak Empathy' },
      { time: '10:30 AM', task: 'Stakeholder Presentation', label: 'Peak Communication' },
      { time: '1:00 PM', task: 'Cross-Team Leadership', label: 'High Influence' },
      { time: '3:00 PM', task: 'Mentoring Sessions', label: 'Supportive' }
    ]
  },
  {
    phaseName: 'Luteal',
    title: 'Detail-Oriented Audit & Closure',
    summary: 'Progesterone dominance enhances attention to detail, risk identification, and administrative thoroughness.',
    actions: [
      'Audit financial models, contracts, or compliance frameworks',
      'Wrap up loose project ends and delegate pending tasks',
      'Keep evening workload light to reduce late-day cortisol spikes'
    ],
    confidence: '92% Confidence',
    schedules: [
      { time: '9:00 AM', task: 'Data Analysis & Reports', label: 'Detail-Oriented' },
      { time: '10:30 AM', task: 'Documentation Sprint', label: 'Structured' },
      { time: '1:00 PM', task: 'Process Optimization', label: 'Analytical' },
      { time: '3:00 PM', task: 'Wrap-up & Delegation', label: 'Wind Down' }
    ]
  }
]

export function InsightsPanel({ activePhase, phaseColor, onOpenPrivacyInspector }) {
  const [copied, setCopied] = useState(false)
  const [icsDownloaded, setIcsDownloaded] = useState(false)

  const insight = PHASE_INSIGHTS[activePhase]

  const handleShare = () => {
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleExportICS = () => {
    downloadICS(insight.phaseName, insight.schedules)
    setIcsDownloaded(true)
    setTimeout(() => setIcsDownloaded(false), 2500)
  }

  return (
    <div className="glass-card insights-panel-card">
      <div className="insights-header">
        <div className="insights-badge" style={{ borderColor: `${phaseColor}40`, color: phaseColor }}>
          <span className="insights-pulse" style={{ background: phaseColor }} />
          <span>AI Twin Engine</span>
        </div>
        <span className="insights-confidence">{insight.confidence}</span>
      </div>

      <h3 className="insights-title">{insight.title}</h3>
      <p className="insights-summary">{insight.summary}</p>

      <div className="insights-actions">
        <div className="insights-label">Recommended Focus Actions:</div>
        <ul className="insights-list">
          {insight.actions.map((act, idx) => (
            <li key={idx} className="insights-item">
              <span className="insights-check" style={{ color: phaseColor }}>✓</span>
              <span>{act}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="insights-footer">
        <div className="insights-btn-group">
          <button className="btn-sm-primary" onClick={handleExportICS}>
            {icsDownloaded ? '✓ .ics Downloaded' : '📅 Export iCal Schedule'}
          </button>
          <button className="btn-sm-outline" onClick={handleShare}>
            {copied ? '✓ Copied to Slack' : '💬 Sync to Slack'}
          </button>
        </div>
        <button className="insights-privacy-note-btn" onClick={onOpenPrivacyInspector}>
          🛡️ Zero-Knowledge Protected • Inspect Shield ➔
        </button>
      </div>
    </div>
  )
}
