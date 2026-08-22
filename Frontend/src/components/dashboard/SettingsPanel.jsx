import { useState } from 'react'

export function SettingsPanel({ activePhaseName, phaseColor, onOpenPrivacyInspector }) {
  const [cycleLength, setCycleLength] = useState(28)
  const [autoSyncSlack, setAutoSyncSlack] = useState(true)
  const [autoSyncCalendar, setAutoSyncCalendar] = useState(true)
  const [zkProtocol, setZkProtocol] = useState('Groth16')
  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="glass-card settings-panel-card">
      <div className="settings-header">
        <div>
          <h3>System & Vault Settings</h3>
          <p className="settings-subtitle">Manage on-device encryption, cycle parameters, and enterprise integration webhooks</p>
        </div>
        <button className="btn-sm-primary" onClick={handleSave}>
          {saved ? '✓ Settings Saved' : '💾 Save Settings'}
        </button>
      </div>

      <div className="settings-sections-grid">
        {/* Section 1: Cycle Parameters */}
        <div className="settings-section">
          <div className="settings-section-title">
            <span>🎡</span>
            <h4>Biological Baseline Parameters</h4>
          </div>
          <div className="settings-field">
            <label>Average Cycle Length (Days)</label>
            <input
              type="number"
              min="21"
              max="35"
              value={cycleLength}
              onChange={(e) => setCycleLength(Number(e.target.value))}
              className="settings-input"
            />
          </div>
          <div className="settings-field">
            <label>Current Phase Calibration</label>
            <div className="phase-pill-display" style={{ borderColor: phaseColor, color: phaseColor }}>
              Current Phase: {activePhaseName} Phase
            </div>
          </div>
        </div>

        {/* Section 2: Zero-Knowledge Privacy Vault */}
        <div className="settings-section">
          <div className="settings-section-title">
            <span>🛡️</span>
            <h4>On-Device Vault & ZK Shield</h4>
          </div>
          <div className="settings-field">
            <label>Zero-Knowledge Proof Circuit Protocol</label>
            <select
              value={zkProtocol}
              onChange={(e) => setZkProtocol(e.target.value)}
              className="settings-select"
            >
              <option value="Groth16">zk-SNARKs (Groth16 - Recommended)</option>
              <option value="PLONK">PLONK Universal SNARK</option>
              <option value="STARK">zk-STARKs (Post-Quantum Ready)</option>
            </select>
          </div>
          <div className="settings-field">
            <label>Local Device Storage Vault</label>
            <div className="vault-usage-bar">
              <div className="vault-usage-fill" style={{ width: '18%' }} />
            </div>
            <span className="vault-usage-text">1.4 MB / 50.0 MB Used (AES-256-GCM Encrypted)</span>
          </div>
          <button className="btn-sm-outline" style={{ marginTop: '0.5rem' }} onClick={onOpenPrivacyInspector}>
            🔍 Run Cryptographic Vault Audit
          </button>
        </div>

        {/* Section 3: Enterprise Integrations */}
        <div className="settings-section">
          <div className="settings-section-title">
            <span>🔌</span>
            <h4>Enterprise Automation Webhooks</h4>
          </div>
          <div className="settings-toggle-field">
            <div>
              <div className="toggle-title">Slack Focus Mode Auto-Sync</div>
              <div className="toggle-desc">Automatically updates Slack status to "Deep Focus Window" during ovulation/follicular peaks</div>
            </div>
            <input
              type="checkbox"
              checked={autoSyncSlack}
              onChange={(e) => setAutoSyncSlack(e.target.checked)}
              className="settings-toggle"
            />
          </div>
          <div className="settings-toggle-field">
            <div>
              <div className="toggle-title">iCal Dynamic Calendar Export</div>
              <div className="toggle-desc">Exports .ics focus schedule blocks to local calendar</div>
            </div>
            <input
              type="checkbox"
              checked={autoSyncCalendar}
              onChange={(e) => setAutoSyncCalendar(e.target.checked)}
              className="settings-toggle"
            />
          </div>
        </div>

        {/* Section 4: Data Ingestion Source */}
        <div className="settings-section">
          <div className="settings-section-title">
            <span>📊</span>
            <h4>Clinical Dataset Ingestion</h4>
          </div>
          <div className="settings-field">
            <label>Primary Telemetry Dataset</label>
            <div className="dataset-badge-box">
              <span className="badge-green">Active Data Source</span>
              <p><strong>mcPHASES Dataset (PhysioNet v1.0.0)</strong></p>
              <span className="dataset-author">University of Toronto • Lin et al. (2025)</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
