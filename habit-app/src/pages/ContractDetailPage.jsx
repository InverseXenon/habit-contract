import { useState, useEffect, useCallback } from "react";
import { useParams, useNavigate, Link, useSearchParams } from "react-router-dom";
import { api } from "../api/client";
import StatusBadge from "../components/StatusBadge";
import RiskPanel from "../components/RiskPanel";

export default function ContractDetailPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();

    const [contract, setContract] = useState(null);
    const [logs, setLogs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [logLoading, setLogLoading] = useState(false);
    const [actionLoading, setActionLoading] = useState(false);
    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");

    // Proof state
    const [showProofForm, setShowProofForm] = useState(false);
    const [proofText, setProofText] = useState("");

    const load = useCallback(async () => {
        try {
            const [c, l] = await Promise.all([api.getContract(id), api.getLogs(id)]);
            setContract(c);
            setLogs(l);
        } catch (e) {
            setError(e.message);
        } finally {
            setLoading(false);
        }
    }, [id]);

    useEffect(() => {
        const sessionId = searchParams.get("session_id");
        if (sessionId) {
            verifyPayment(sessionId);
        } else {
            load();
        }
    }, [id, load, searchParams]);

    async function verifyPayment(sessionId) {
        setLoading(true);
        try {
            await api.verifyPayment(id, sessionId);
            flash("💰 Payment Verified! Your habit is now ACTIVE.");
            await load();
            // Clear URL params
            navigate(`/contracts/${id}`, { replace: true });
        } catch (e) {
            flash(e.message, "error");
            load();
        }
    }

    function flash(msg, type = "success") {
        if (type === "success") setSuccess(msg);
        else setError(msg);
        setTimeout(() => { setSuccess(""); setError(""); }, 4500);
    }

    async function handleActivate() {
        setActionLoading(true);
        try {
            const c = await api.activateContract(id);
            setContract(c);
            flash("✅ Habit Started! Stay consistent.");
        } catch (e) {
            flash(e.message, "error");
        } finally {
            setActionLoading(false);
        }
    }

    async function handleStripePay() {
        setActionLoading(true);
        try {
            const { url } = await api.getStripeSession(id);
            if (url) {
                window.location.href = url; // Redirect to Stripe
            }
        } catch (e) {
            flash(e.message, "error");
            setActionLoading(false);
        }
    }

    async function handleCancel() {
        if (!confirm("Delete this habit plan? This cannot be undone.")) return;
        setActionLoading(true);
        try {
            await api.deleteContract(id);
            navigate("/");
        } catch (e) {
            flash(e.message, "error");
            setActionLoading(false);
        }
    }

    async function handleLogToday() {
        if (!proofText.trim()) {
            flash("Please provide some proof of your work.", "error");
            return;
        }
        setLogLoading(true);
        try {
            const today = new Date().toISOString().split("T")[0];
            await api.addLog(id, today, proofText);
            flash("🚀 Proof submitted! Waiting for manual/AI verification.");
            setShowProofForm(false);
            setProofText("");
            await load();
        } catch (e) {
            flash(e.message, "error");
        } finally {
            setLogLoading(false);
        }
    }

    if (loading) return (
        <div className="page">
            <div className="container" style={{ display: "flex", justifyContent: "center", paddingTop: 120 }}>
                <div className="spinner" style={{ width: 44, height: 44, borderWidth: 3 }} />
            </div>
        </div>
    );

    if (error && !contract) return (
        <div className="page">
            <div className="container">
                <div className="alert alert-error">⚠️ {error}</div>
                <Link to="/" className="btn btn-secondary" style={{ marginTop: 12 }}>← Back to Home</Link>
            </div>
        </div>
    );

    const summary = contract?.summary || {};
    const progress = Math.min(summary.completion_percentage || 0, 100);
    const isActive = contract?.status === "ACTIVE";
    const isDraft = contract?.status === "DRAFT";
    const isTerminal = ["COMPLETED", "FAILED", "CANCELLED"].includes(contract?.status);
    const needsPayment = contract?.stake_amount > 0 && !contract?.is_paid;

    const today = new Date().toISOString().split("T")[0];
    const alreadyLoggedToday = logs.some(l => l.completed_date === today);

    return (
        <div className="page container">
            <div className="mb-48 m-72">
                <Link to="/" className="nav-link" style={{ padding: '0', color: 'var(--text-secondary)', fontSize: '1rem', fontWeight: 600 }}>
                    ← Back to Dashboard
                </Link>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: 40, alignItems: 'start' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 40 }}>
                    <div className="card">
                        <div className="flex-between mb-32">
                            <StatusBadge status={contract.status} />
                            <div className="badge badge-completed" style={{ fontSize: '0.9rem' }}>
                                {contract.stake_amount > 0 ? `🛡️ ₹${contract.stake_amount} ON STAKE` : "TRAINING MODE"}
                            </div>
                        </div>
                        <h1 className="hero-title gradient-text" style={{ fontSize: '3rem', textAlign: 'left', marginBottom: 16 }}>{contract.title}</h1>
                        <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem', maxWidth: '80%' }}>
                            {contract.description || "Building discipline through consistency."}
                        </p>
                    </div>

                    {isDraft && needsPayment && (
                        <div className="payment-portal animate-flow" style={{ background: 'var(--surface-high)', border: '2px solid var(--accent-primary)', borderRadius: 32, padding: 40 }}>
                            <h2 className="gradient-text mb-16">Start Your Habit</h2>
                            <p style={{ color: "var(--text-secondary)", marginBottom: "32px", fontSize: '1.05rem', lineHeight: 1.5 }}>
                                To begin this habit, you must stake <strong style={{ color: '#fff' }}>₹{contract.stake_amount}</strong> via Stripe.
                                Funds are held securely and returned once you complete your goal.
                            </p>
                            <button className="btn btn-primary" onClick={handleStripePay} disabled={actionLoading} style={{ width: '100%', fontSize: '1.2rem', height: 72 }}>
                                {actionLoading ? <div className="spinner" style={{ width: 24, height: 24 }} /> : "Secure My Stake 💳"}
                            </button>
                            <p style={{ fontSize: "0.85rem", marginTop: 20, opacity: 0.5, textAlign: 'center' }}>
                                Secured by Stripe. RBI regulations apply.
                            </p>
                        </div>
                    )}

                    {(isActive || isTerminal) && (
                        <div className="card">
                            <div className="flex-between mb-16">
                                <h3 className="gradient-text" style={{ fontSize: '1.5rem' }}>Mission Intelligence</h3>
                                <span className="accent-text" style={{ fontWeight: 900, fontSize: '1.5rem' }}>{progress}%</span>
                            </div>
                            <div className="progress-container" style={{ height: 20, borderRadius: 10, background: 'rgba(255,255,255,0.05)' }}>
                                <div className="progress-fill" style={{ width: `${progress}%` }} />
                            </div>

                            <div className="stats-grid mt-32" style={{ gridTemplateColumns: 'repeat(3, 1fr)', gap: 20 }}>
                                <div className="stat-card" style={{ background: 'var(--surface-bright)', border: '1px solid var(--border-md)' }}>
                                    <span className="stat-value" style={{ color: 'var(--success)' }}>{summary.actual_logs || 0}</span>
                                    <span className="stat-label">Verified</span>
                                </div>
                                <div className="stat-card" style={{ background: 'var(--surface-bright)', border: '1px solid var(--border-md)' }}>
                                    <span className="stat-value">{summary.required_logs || "?"}</span>
                                    <span className="stat-label">Target</span>
                                </div>
                                <div className="stat-card" style={{ background: 'var(--surface-bright)', border: '1px solid var(--border-md)' }}>
                                    <span className="stat-value" style={{ color: 'var(--accent-secondary)' }}>{summary.days_remaining || 0}</span>
                                    <span className="stat-label">Remaining</span>
                                </div>
                            </div>
                        </div>
                    )}

                    <div className="card">
                        <h3 className="section-title gradient-text mb-24">Track Progress</h3>
                        <div style={{ display: 'flex', gap: 16, flexDirection: 'column' }}>
                            {isDraft && !needsPayment && (
                                <button className="btn btn-primary" onClick={handleActivate} disabled={actionLoading} style={{ height: 60, fontSize: '1.1rem' }}>
                                    {actionLoading ? "Starting..." : "Begin Habit"}
                                </button>
                            )}
                            {isActive && !showProofForm && (
                                <button
                                    className={`btn ${alreadyLoggedToday ? 'btn-secondary' : 'btn-success'}`}
                                    onClick={() => setShowProofForm(true)}
                                    disabled={alreadyLoggedToday}
                                    style={{ height: 64, fontSize: '1.1rem' }}
                                >
                                    {alreadyLoggedToday ? "✓ COMPLETED FOR TODAY" : "� LOG YOUR WORK"}
                                </button>
                            )}

                            {showProofForm && (
                                <div className="animate-flow" style={{ background: 'var(--surface-high)', padding: 32, borderRadius: 24, border: '1px solid var(--border-bright)' }}>
                                    <h4 className="mb-16 gradient-text">What did you do today?</h4>
                                    <textarea
                                        className="mb-24"
                                        placeholder="Describe your progress... AI will help verify."
                                        style={{ width: '100%', minHeight: 140, background: 'var(--bg)', color: 'white', border: '1px solid var(--border-md)', borderRadius: 16, padding: 20, fontSize: '1rem', outline: 'none' }}
                                        value={proofText}
                                        onChange={(e) => setProofText(e.target.value)}
                                    />
                                    <div style={{ display: 'flex', gap: 16 }}>
                                        <button className="btn btn-success" onClick={handleLogToday} disabled={logLoading} style={{ flex: 1, height: 56 }}>
                                            {logLoading ? <div className="spinner" style={{ width: 18, height: 18 }} /> : "SAVE LOG"}
                                        </button>
                                        <button className="btn btn-secondary" onClick={() => setShowProofForm(false)} style={{ height: 56, padding: '0 32px' }}>CANCEL</button>
                                    </div>
                                </div>
                            )}

                            <button className="btn btn-danger" onClick={handleCancel} disabled={actionLoading} style={{ opacity: 0.6, fontSize: '0.9rem', marginTop: 12 }}>
                                STOP HABIT
                            </button>
                        </div>
                    </div>

                    <div className="card">
                        <h3 className="section-title gradient-text mb-24">Habit Logs</h3>
                        {logs.length === 0 ? (
                            <p className="student-label" style={{ fontSize: '1.1rem' }}>No logs recorded yet.</p>
                        ) : (
                            <div className="flex-column" style={{ gap: 16 }}>
                                {logs.map(l => (
                                    <div key={l.id} className="log-item" style={{ background: 'var(--surface-bright)', padding: 24, borderRadius: 20, border: '1px solid var(--border-dim)' }}>
                                        <div className="flex-between mb-12">
                                            <span style={{ fontWeight: 800, fontSize: '1rem', color: 'var(--text-secondary)' }}>{l.completed_date}</span>
                                            <span className={`status-badge status-${l.verification_status}`}>
                                                {l.verification_status.toUpperCase()}
                                            </span>
                                        </div>
                                        <p style={{ fontSize: '1.05rem', lineHeight: 1.5 }}>{l.proof_text}</p>
                                        {l.admin_comment && (
                                            <div className="mt-16" style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', fontStyle: 'italic', background: 'rgba(255, 255, 255, 0.03)', padding: '10px 16px', borderRadius: 10, lineHeight: 1.5 }}>
                                                {l.admin_comment}
                                            </div>
                                        )}
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </div>

                <div style={{ display: 'flex', flexDirection: 'column', gap: 40 }}>
                    {!isTerminal && <RiskPanel contract={contract} />}

                    <div className="card">
                        <h3 className="section-title gradient-text mb-24">Habit Schedule</h3>
                        <div className="flex-between mb-16">
                            <span className="student-label">ACTIVATION</span>
                            <span style={{ fontWeight: 800 }}>{contract.start_date}</span>
                        </div>
                        <div className="flex-between mb-16">
                            <span className="student-label">TERMINATION</span>
                            <span style={{ fontWeight: 800 }}>{contract.end_date}</span>
                        </div>
                        <div className="flex-between">
                            <span className="student-label">MIN. FREQUENCY</span>
                            <span className="accent-text" style={{ fontWeight: 900 }}>{contract.required_frequency_per_week} / WEEK</span>
                        </div>
                    </div>

                    {success && <div className="alert alert-success animate-float" style={{ position: 'fixed', bottom: 32, right: 32, zIndex: 2000 }}>{success}</div>}
                    {error && <div className="alert alert-error">{error}</div>}
                </div>
            </div>
        </div>
    );
}

