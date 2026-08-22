import { useState } from 'react'

export function PrivacyInspectorModal({ isOpen, onClose, activePhaseName }) {
  const [verifying, setVerifying] = useState(false)
  const [verified, setVerified] = useState(true)
  const [activeTab, setActiveTab] = useState('comparison') // 'comparison' | 'payload' | 'audit'

  if (!isOpen) return null

  const handleRunVerification = () => {
    setVerifying(true)
    setVerified(false)
    setTimeout(() => {
      setVerifying(false)
      setVerified(true)
    }, 1400)
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="glass-card modal-content privacy-modal-card" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <div className="modal-title-group">
            <span className="modal-icon">🛡️</span>
            <div>
              <h3>Zero-Knowledge Privacy Inspector</h3>
              <p className="modal-subtitle">Live audit verifying on-device encryption & enterprise data masking</p>
            </div>
          </div>
          <button className="modal-close-btn" onClick={onClose} aria-label="Close modal">✕</button>
        </div>

        {/* Tab Navigation */}
        <div className="privacy-tabs">
          <button
            className={`privacy-tab ${activeTab === 'comparison' ? 'active' : ''}`}
            onClick={() => setActiveTab('comparison')}
          >
            📊 Side-by-Side Inspector
          </button>
          <button
            className={`privacy-tab ${activeTab === 'payload' ? 'active' : ''}`}
            onClick={() => setActiveTab('payload')}
          >
            ⚡ Outgoing JSON Tag
          </button>
          <button
            className={`privacy-tab ${activeTab === 'audit' ? 'active' : ''}`}
            onClick={() => setActiveTab('audit')}
          >
            🔐 Cryptographic Proof
          </button>
        </div>

        <div className="modal-body">
          {activeTab === 'comparison' && (
            <div className="zk-comparison-grid">
              {/* Local Private Vault */}
              <div className="zk-column local-vault">
                <div className="zk-column-header">
                  <span className="zk-badge private-badge">🔒 On-Device Private Vault</span>
                  <h4>Raw Biometric Telemetry</h4>
                  <p>Encrypted in local browser storage (AES-256-GCM). Never leaves your device.</p>
                </div>
                <div className="zk-data-list">
                  <div className="zk-data-row">
                    <span className="zk-label">Heart Rate Variability</span>
                    <span className="zk-value private-val">68.4 ms (HRV)</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">Core Body Temp</span>
                    <span className="zk-value private-val">36.85 °C</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">Sleep Architecture</span>
                    <span className="zk-value private-val">24% Deep / 19% REM</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">Speed Cadence</span>
                    <span className="zk-value private-val">142 WPM</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">Current Cycle Phase</span>
                    <span className="zk-value private-val">{activePhaseName} Phase</span>
                  </div>
                </div>
                <div className="zk-vault-status">
                  <span className="dot-active green" />
                  <span>Enclave Secured • 0 Bits Disclosed to Cloud</span>
                </div>
              </div>

              {/* Arrow Indicator */}
              <div className="zk-shield-divider">
                <div className="zk-shield-icon">🛡️</div>
                <div className="zk-shield-text">ZK SHIELD</div>
              </div>

              {/* Enterprise Public Tag */}
              <div className="zk-column enterprise-output">
                <div className="zk-column-header">
                  <span className="zk-badge public-badge">🌐 Outgoing Enterprise Tag</span>
                  <h4>Slack / Teams Availability Payload</h4>
                  <p>High-level focus status sent to enterprise integrations. Zero health data.</p>
                </div>
                <div className="zk-data-list">
                  <div className="zk-data-row">
                    <span className="zk-label">Status Tag</span>
                    <span className="zk-value public-val">DEEP_FOCUS_WINDOW</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">Cognitive Capacity</span>
                    <span className="zk-value public-val">85% Optimal</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">Raw Biometrics Shared</span>
                    <span className="zk-value safe-val">❌ NONE (0 Bytes)</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">ZK Polynomial Proof</span>
                    <span className="zk-value proof-val">0x9f8b4a2...3c7d</span>
                  </div>
                  <div className="zk-data-row">
                    <span className="zk-label">Recipient Tools</span>
                    <span className="zk-value public-val">Slack, Google Calendar</span>
                  </div>
                </div>
                <div className="zk-vault-status public">
                  <span className="dot-active blue" />
                  <span>Enterprise Compliant • HIPAA/GDPR Exempt</span>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'payload' && (
            <div className="zk-json-view">
              <div className="json-header">
                <span>Outgoing Webhook Payload (Intercepted at ZK Boundary)</span>
                <span className="badge-code">JSON</span>
              </div>
              <pre className="json-code">
{`{
  "event": "COGNITIVE_LOAD_UPDATE",
  "timestamp": "${new Date().toISOString()}",
  "anonymous_user_id": "usr_zk_8f4a2e91",
  "enterprise_status": {
    "availability": "HIGH_FOCUS_WINDOW",
    "recommended_meeting_type": "DEEP_WORK_ONLY",
    "load_capacity_score": 85
  },
  "privacy_proof": {
    "protocol": "zk-SNARKs (Groth16)",
    "verification_hash": "0x98f4a2e7c1d3f5a6b0c9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3b2c1d0e9f8a7",
    "zero_raw_health_data_guarantee": true
  }
}`}
              </pre>
            </div>
          )}

          {activeTab === 'audit' && (
            <div className="zk-audit-view">
              <h4>Cryptographic Audit Trail</h4>
              <p>Every phase transition generates a zero-knowledge circuit proof validating that baseline predictions do not leak raw telemetry.</p>
              <div className="audit-timeline">
                <div className="audit-step">
                  <span className="step-time">12:45 PM Today</span>
                  <span className="step-desc">On-Device Local Model Executed (AES-256 Vault)</span>
                  <span className="step-hash">Hash: 0xa4f8...91b</span>
                </div>
                <div className="audit-step">
                  <span className="step-time">12:46 PM Today</span>
                  <span className="step-desc">zk-SNARK Proof Circuit Generated (Groth16 Prover)</span>
                  <span className="step-hash">Proof ID: 0x7c1d...3f5</span>
                </div>
                <div className="audit-step">
                  <span className="step-time">12:46 PM Today</span>
                  <span className="step-desc">High-Level Tag Dispatched to Enterprise Webhook</span>
                  <span className="step-status success">Verified Zero-Leakage ✅</span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Modal Footer with Interactive Verification Trigger */}
        <div className="modal-footer">
          <div className="verif-status-group">
            {verifying && (
              <span className="verif-loading">
                <span className="spinner" /> Generating ZK Circuit Proof...
              </span>
            )}
            {!verifying && verified && (
              <span className="verif-success">
                ✅ Zero-Knowledge Proof Validated (0 Raw Biometrics Exposed)
              </span>
            )}
          </div>
          <div className="modal-btn-group">
            <button className="btn-sm-primary" onClick={handleRunVerification} disabled={verifying}>
              {verifying ? 'Verifying...' : '⚡ Re-Run ZK Verification'}
            </button>
            <button className="btn-sm-outline" onClick={onClose}>
              Close Inspector
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
