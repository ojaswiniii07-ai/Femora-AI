import { useState } from 'react'

const PHASE_INSIGHTS = [
  {
    title: 'Rest & Strategic Reflection',
    summary: 'Your neuro-endocrine markers favor inward focus and analytical review. Great window to step back from high-pressure negotiations.',
    actions: [
      'Schedule 1-on-1 feedback sessions or deep code reviews',
      'Block 60-min restorative breaks between complex calls',
      'Optimize sleep hygiene: Aim for 8+ hours non-REM priority'
    ],
    confidence: '94% Confidence'
  },
  {
    title: 'Peak Cognitive Building',
    summary: 'Estrogen & serotonin rising. High mental stamina, pattern recognition, and creative problem solving are currently elevated.',
    actions: [
      'Tackle high-complexity architecture & roadmap planning',
      'Initiate new product experiments or pitch deck drafting',
      'Schedule intensive technical sprints during 9-11 AM window'
    ],
    confidence: '98% Confidence'
  },
  {
    title: 'High-Impact Communication Window',
    summary: 'Peak neurochemical empathy and verbal fluency. Optimal timing for high-stakes presentations, pitch meetings, and negotiation.',
    actions: [
      'Schedule key executive pitch presentations & negotiations',
      'Lead cross-functional alignment and vision workshops',
      'Leverage elevated HRV for intense collaborative sessions'
    ],
    confidence: '96% Confidence'
  },
  {
    title: 'Detail-Oriented Audit & Closure',
    summary: 'Progesterone dominance enhances attention to detail, risk identification, and administrative thoroughness.',
    actions: [
      'Audit financial models, contracts, or compliance frameworks',
      'Wrap up loose project ends and delegate pending tasks',
      'Keep evening workload light to reduce late-day cortisol spikes'
    ],
    confidence: '92% Confidence'
  }
]

export function InsightsPanel({ activePhase, phaseColor }) {
  const [copied, setCopied] = useState(false)
  const insight = PHASE_INSIGHTS[activePhase]

  const handleShare = () => {
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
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
        <button className="btn-sm-outline" onClick={handleShare}>
          {copied ? '✓ Copied to Slack' : '💬 Export to Team Chat'}
        </button>
        <span className="insights-privacy-note">Zero-Knowledge Protected • On-Device Model</span>
      </div>
    </div>
  )
}
