import { useState } from "react";
import { api } from "../api/client";

/**
 * RiskPanel — fetches and displays AI risk analysis for a contract.
 */
export default function RiskPanel({ contract }) {
    const [risk, setRisk] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    async function fetchRisk() {
        setLoading(true);
        setError("");
        try {
            const result = await api.riskAnalysis({
                title: contract.title,
                required_frequency_per_week: contract.required_frequency_per_week,
                start_date: contract.start_date,
                end_date: contract.end_date,
            });
            setRisk(result);
        } catch (e) {
            setError(e.message);
        } finally {
            setLoading(false);
        }
    }

    const riskColors = {
        LOW: "#10b981",
        MEDIUM: "#f59e0b",
        HIGH: "#ef4444",
    };

    const riskLabels = {
        LOW: "Low Risk",
        MEDIUM: "Moderate Risk",
        HIGH: "High Risk",
    };

    const color = risk ? riskColors[risk.risk_level] : "var(--text-secondary)";

    return (
        <div style={{ marginTop: 2 }}>
            {!risk && !loading && (
                <div className="card" style={{ textAlign: "center", background: 'rgba(255,255,255,0.02)', borderStyle: 'dashed' }}>
                    <h3 className="section-title" style={{ justifyContent: 'center' }}>🧠 AI Risk Check</h3>
                    <p style={{ color: "var(--text-secondary)", marginBottom: 24, fontSize: "0.9rem" }}>
                        Let AI evaluate how realistic your habit plan is.
                    </p>
                    <button className="btn btn-ai" onClick={fetchRisk}>
                        ✨ Run Analysis
                    </button>
                </div>
            )}

            {loading && (
                <div className="card" style={{ textAlign: "center", padding: 48 }}>
                    <div className="spinner" style={{ width: 32, height: 32, borderWidth: 3, margin: "0 auto 16px" }} />
                    <p className="accent-text" style={{ fontWeight: 600 }}>Analyzing your plan...</p>
                </div>
            )}

            {error && <div className="alert alert-error">⚠️ {error}</div>}

            {risk && !loading && (
                <div className="card" style={{ borderColor: `${color}60`, background: `linear-gradient(135deg, rgba(255,255,255,0.02), ${color}08)` }}>
                    <div className="flex-between mb-24">
                        <h3 className="section-title" style={{ marginBottom: 0 }}>🧠 AI Risk Check</h3>
                        <span style={{
                            color: color,
                            fontWeight: 800,
                            fontSize: '0.75rem',
                            letterSpacing: '0.05em',
                            padding: '4px 12px',
                            border: `1px solid ${color}40`,
                            borderRadius: '6px',
                            background: `${color}10`
                        }}>
                            {riskLabels[risk.risk_level] || risk.risk_level}
                        </span>
                    </div>

                    <p style={{ color: "var(--text-secondary)", fontSize: "0.95rem", lineHeight: 1.7, marginBottom: 24 }}>
                        {risk.reason}
                    </p>

                    {risk.tips && risk.tips.length > 0 && (
                        <div style={{ marginBottom: 24 }}>
                            <p style={{ fontSize: '0.8rem', fontWeight: 700, color: 'var(--text-dim)', marginBottom: 8, textTransform: 'uppercase' }}>Tips to improve</p>
                            <ul style={{ paddingLeft: 20, color: 'var(--text-secondary)', fontSize: '0.9rem', lineHeight: 1.8 }}>
                                {risk.tips.map((tip, i) => <li key={i}>{tip}</li>)}
                            </ul>
                        </div>
                    )}

                    <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                        <button
                            onClick={fetchRisk}
                            className="btn btn-secondary"
                            style={{ padding: '8px 20px', fontSize: '0.8rem' }}
                        >
                            Re-analyze
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}
