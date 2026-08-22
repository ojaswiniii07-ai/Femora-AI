import { useState } from 'react'

export function MLPredictorPanel({ activePhaseName, phaseColor }) {
    const [modelType, setModelType] = useState('perimenopause') // 'perimenopause' or 'cognitive'
    const [inputs, setInputs] = useState({
        age: 42,
        hrv: 50,
        sleep_hours: 7.5,
        energy: 5.0,
        symptom_severity: 2.0,
        phase: 'follicular'
    })
    const [loading, setLoading] = useState(false)
    const [result, setResult] = useState(null)
    const [error, setError] = useState(null)

    const handleInputChange = (field, val) => {
        setInputs(prev => ({
            ...prev,
            [field]: val
        }))
    }

    const runInference = () => {
        setLoading(true)
        setError(null)
        setResult(null)

        fetch('http://127.0.0.1:8000/api/v1/predict/interactive', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                model_name: modelType,
                age: Number(inputs.age),
                hrv: Number(inputs.hrv),
                sleep_hours: Number(inputs.sleep_hours),
                energy: Number(inputs.energy),
                symptom_severity: Number(inputs.symptom_severity),
                phase: inputs.phase
            })
        })
            .then(res => {
                if (!res.ok) throw new Error('Inference execution failed')
                return res.json()
            })
            .then(data => {
                setResult(data)
                setLoading(false)
            })
            .catch(err => {
                console.error('Error running inference:', err)
                setError(err.message)
                setLoading(false)
            })
    }

    return (
        <div className="glass-card ml-predictor-card">
            <div className="ml-predictor-header">
                <h3 className="dash-card-title">Interactive AI Twin Engine</h3>
                <p className="dash-subtitle">Simulate neurochemical and biological states directly on custom parameters</p>
            </div>

            <div className="ml-predictor-body" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px', marginTop: '20px' }}>
                {/* Input Parameters Section */}
                <div className="ml-inputs-section">
                    <div className="model-select-tabs" style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
                        <button
                            className={`btn-sm-primary ${modelType === 'perimenopause' ? '' : 'btn-sm-outline'}`}
                            style={{ flex: 1, backgroundColor: modelType === 'perimenopause' ? phaseColor : 'transparent', border: `1px solid ${phaseColor}` }}
                            onClick={() => setModelType('perimenopause')}
                        >
                            Perimenopause Risk
                        </button>
                        <button
                            className={`btn-sm-primary ${modelType === 'cognitive' ? '' : 'btn-sm-outline'}`}
                            style={{ flex: 1, backgroundColor: modelType === 'cognitive' ? phaseColor : 'transparent', border: `1px solid ${phaseColor}` }}
                            onClick={() => setModelType('cognitive')}
                        >
                            Cognitive Scheduler
                        </button>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
                        {modelType === 'perimenopause' && (
                            <div className="input-group">
                                <label style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '12px', marginBottom: '4px' }}>
                                    <span>User Age</span>
                                    <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{inputs.age} years</span>
                                </label>
                                <input
                                    type="range"
                                    min="20"
                                    max="65"
                                    step="1"
                                    value={inputs.age}
                                    onChange={(e) => handleInputChange('age', e.target.value)}
                                    style={{ width: '100%', accentColor: phaseColor }}
                                />
                            </div>
                        )}

                        <div className="input-group">
                            <label style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '12px', marginBottom: '4px' }}>
                                <span>Heart Rate Variability (HRV Base)</span>
                                <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{inputs.hrv} ms</span>
                            </label>
                            <input
                                type="range"
                                min="10"
                                max="120"
                                step="1"
                                value={inputs.hrv}
                                onChange={(e) => handleInputChange('hrv', e.target.value)}
                                style={{ width: '100%', accentColor: phaseColor }}
                            />
                        </div>

                        <div className="input-group">
                            <label style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '12px', marginBottom: '4px' }}>
                                <span>Sleep Hours</span>
                                <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{inputs.sleep_hours} hrs</span>
                            </label>
                            <input
                                type="range"
                                min="3"
                                max="12"
                                step="0.5"
                                value={inputs.sleep_hours}
                                onChange={(e) => handleInputChange('sleep_hours', e.target.value)}
                                style={{ width: '100%', accentColor: phaseColor }}
                            />
                        </div>

                        <div className="input-group">
                            <label style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '12px', marginBottom: '4px' }}>
                                <span>Daily Energy Level</span>
                                <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{inputs.energy} / 10</span>
                            </label>
                            <input
                                type="range"
                                min="1"
                                max="10"
                                step="0.5"
                                value={inputs.energy}
                                onChange={(e) => handleInputChange('energy', e.target.value)}
                                style={{ width: '100%', accentColor: phaseColor }}
                            />
                        </div>

                        <div className="input-group">
                            <label style={{ display: 'flex', justifyContent: 'space-between', color: 'var(--text-muted)', fontSize: '12px', marginBottom: '4px' }}>
                                <span>Symptom Severity</span>
                                <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{inputs.symptom_severity} / 10</span>
                            </label>
                            <input
                                type="range"
                                min="0"
                                max="10"
                                step="0.5"
                                value={inputs.symptom_severity}
                                onChange={(e) => handleInputChange('symptom_severity', e.target.value)}
                                style={{ width: '100%', accentColor: phaseColor }}
                            />
                        </div>

                        <div className="input-group" style={{ display: 'flex', flexDirection: 'column' }}>
                            <label style={{ color: 'var(--text-muted)', fontSize: '12px', marginBottom: '4px' }}>Cycle Phase Context</label>
                            <select
                                value={inputs.phase}
                                onChange={(e) => handleInputChange('phase', e.target.value)}
                                style={{
                                    width: '100%',
                                    padding: '8px 12px',
                                    background: 'rgba(255,255,255,0.05)',
                                    border: '1px solid rgba(255,255,255,0.1)',
                                    borderRadius: '6px',
                                    color: 'var(--text-primary)',
                                    outline: 'none',
                                    cursor: 'pointer'
                                }}
                            >
                                <option value="menstrual">Menstrual (🌙 Rest & Reflect)</option>
                                <option value="follicular">Follicular (🌱 Rising Energy)</option>
                                <option value="ovulatory">Ovulation (☀️ Peak Capacity)</option>
                                <option value="luteal">Luteal (🍂 Wind Down)</option>
                            </select>
                        </div>

                        <button
                            onClick={runInference}
                            disabled={loading}
                            className="btn-sm-primary"
                            style={{
                                width: '100%',
                                padding: '12px',
                                marginTop: '10px',
                                fontSize: '14px',
                                fontWeight: '600',
                                background: phaseColor,
                                transition: 'all 0.2s',
                                cursor: 'pointer'
                            }}
                        >
                            {loading ? 'Evaluating Model...' : '🔮 Run AI Inference'}
                        </button>
                    </div>
                </div>

                {/* Prediction Results Visualizer */}
                <div className="ml-results-section" style={{ background: 'rgba(255,255,255,0.02)', border: '1px solid rgba(255,255,255,0.05)', borderRadius: '12px', padding: '20px', display: 'flex', flexDirection: 'column', justifyContent: 'center', minHeight: '300px' }}>
                    {!result && !loading && !error && (
                        <div style={{ textAlign: 'center', color: 'var(--text-muted)' }}>
                            <span style={{ fontSize: '40px', display: 'block', marginBottom: '10px' }}>🔮</span>
                            <p>Adjust variables and trigger the model to visualize prediction outputs securely</p>
                        </div>
                    )}

                    {loading && (
                        <div style={{ textAlign: 'center', color: 'var(--text-muted)' }}>
                            <div className="spinner" style={{ border: `3px solid rgba(255,255,255,0.1)`, borderTop: `3px solid ${phaseColor}`, borderRadius: '50%', width: '40px', height: '40px', animation: 'spin 1s linear infinite', margin: '0 auto 15px' }} />
                            <style>{`@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }`}</style>
                            <p>Computing XGBoost neural classification matrices...</p>
                        </div>
                    )}

                    {error && (
                        <div style={{ textAlign: 'center', color: 'var(--accent-rose)' }}>
                            <span style={{ fontSize: '40px', display: 'block', marginBottom: '10px' }}>⚠️</span>
                            <p>{error}</p>
                        </div>
                    )}

                    {result && (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                            <div>
                                <span className="insights-badge" style={{ borderColor: `${phaseColor}40`, color: phaseColor, fontSize: '11px', display: 'inline-block', marginBottom: '8px' }}>
                                    {result.model_name}
                                </span>
                                <h4 style={{ fontSize: '16px', fontWeight: '500', color: 'var(--text-muted)' }}>Inference Output</h4>
                                <div style={{ fontSize: '22px', fontWeight: '700', color: 'var(--text-primary)', marginTop: '8px', wordBreak: 'break-word', borderLeft: `4px solid ${phaseColor}`, paddingLeft: '12px' }}>
                                    {result.prediction_label}
                                </div>
                            </div>

                            {/* Confidence / Risk Score Bar */}
                            <div>
                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', color: 'var(--text-muted)', marginBottom: '6px' }}>
                                    <span>{modelType === 'perimenopause' ? 'Risk Score' : 'Model Certainty'}</span>
                                    <span>
                                        {modelType === 'perimenopause'
                                            ? `${(result.probabilities[1] * 100).toFixed(2)}%`
                                            : `${(result.confidence * 100).toFixed(2)}%`
                                        }
                                    </span>
                                </div>
                                <div style={{ height: '8px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', overflow: 'hidden' }}>
                                    <div style={{
                                        height: '100%',
                                        width: modelType === 'perimenopause'
                                            ? `${result.probabilities[1] * 100}%`
                                            : `${result.confidence * 100}%`,
                                        background: modelType === 'perimenopause'
                                            ? `hsl(${Math.max(0, 120 - result.probabilities[1] * 120)}, 80%, 55%)`
                                            : phaseColor,
                                        borderRadius: '4px',
                                        transition: 'width 0.6s cubic-bezier(0.1, 0.8, 0.2, 1)'
                                    }} />
                                </div>
                            </div>

                            {/* Probabilities distribution chart */}
                            {result.probabilities && result.probabilities.length > 0 && (
                                <div>
                                    <h5 style={{ fontSize: '12px', color: 'var(--text-muted)', display: 'block', marginBottom: '10px' }}>Probability Distribution</h5>
                                    <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                                        {modelType === 'perimenopause' ? (
                                            <>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px' }}>
                                                    <span style={{ color: 'var(--text-muted)' }}>Stable Rhythm:</span>
                                                    <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{(result.probabilities[0] * 100).toFixed(1)}%</span>
                                                </div>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px' }}>
                                                    <span style={{ color: 'var(--text-muted)' }}>Transition Risk:</span>
                                                    <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{(result.probabilities[1] * 100).toFixed(1)}%</span>
                                                </div>
                                            </>
                                        ) : (
                                            <>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px' }}>
                                                    <span style={{ color: 'var(--text-muted)' }}>Low Energy (Rest):</span>
                                                    <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{(result.probabilities[0] * 100).toFixed(1)}%</span>
                                                </div>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px' }}>
                                                    <span style={{ color: 'var(--text-muted)' }}>Empathy (Meetings):</span>
                                                    <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{(result.probabilities[1] * 100).toFixed(1)}%</span>
                                                </div>
                                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px' }}>
                                                    <span style={{ color: 'var(--text-muted)' }}>Peak Energy (Focus):</span>
                                                    <span style={{ color: 'var(--text-primary)', fontWeight: '600' }}>{(result.probabilities[2] * 100).toFixed(1)}%</span>
                                                </div>
                                            </>
                                        )}
                                    </div>
                                </div>
                            )}

                            {/* Metadata */}
                            <div style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '15px', marginTop: '10px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', fontSize: '11px', color: 'var(--text-muted)' }}>
                                <div>
                                    <span style={{ display: 'block' }}>Engine Framework</span>
                                    <span style={{ color: 'var(--text-primary)', fontWeight: '500' }}>{result.framework}</span>
                                </div>
                                <div>
                                    <span style={{ display: 'block' }}>Inference Latency</span>
                                    <span style={{ color: 'var(--text-primary)', fontWeight: '500' }}>{result.execution_time_ms} ms</span>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
