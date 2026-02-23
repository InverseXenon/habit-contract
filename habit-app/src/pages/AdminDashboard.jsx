import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";

const ADMIN_ID = "admin@123";
const ADMIN_PASS = "password";

function AdminLogin({ onLogin }) {
    const [id, setId] = useState("");
    const [pass, setPass] = useState("");
    const [err, setErr] = useState("");
    const [loading, setLoading] = useState(false);

    function handleSubmit(e) {
        e.preventDefault();
        setLoading(true);
        setErr("");
        setTimeout(() => {
            if (id === ADMIN_ID && pass === ADMIN_PASS) {
                sessionStorage.setItem("admin_auth", "true");
                onLogin();
            } else {
                setErr("Invalid credentials. Access denied.");
                setLoading(false);
            }
        }, 600);
    }

    return (
        <div className="page" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', minHeight: '100vh', paddingTop: 0 }}>
            <div className="card" style={{ width: '100%', maxWidth: 440, padding: 48 }}>
                <div style={{ textAlign: 'center', marginBottom: 40 }}>
                    <div style={{ fontSize: '3rem', marginBottom: 16 }}>🔒</div>
                    <h2 className="gradient-text" style={{ fontSize: '1.8rem', marginBottom: 8 }}>Admin Dashboard</h2>
                    <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem' }}>Restricted Access</p>
                </div>

                {err && (
                    <div className="alert alert-error" style={{ marginBottom: 24, padding: '12px 16px' }}>
                        ⛔ {err}
                    </div>
                )}

                <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
                    <div className="form-group" style={{ marginBottom: 0 }}>
                        <label className="form-label">Admin ID</label>
                        <input
                            className="form-input"
                            type="text"
                            placeholder="admin@123"
                            value={id}
                            onChange={e => setId(e.target.value)}
                            required
                            autoComplete="username"
                        />
                    </div>
                    <div className="form-group" style={{ marginBottom: 0 }}>
                        <label className="form-label">Password</label>
                        <input
                            className="form-input"
                            type="password"
                            placeholder="••••••••"
                            value={pass}
                            onChange={e => setPass(e.target.value)}
                            required
                            autoComplete="current-password"
                        />
                    </div>
                    <button
                        type="submit"
                        className="btn btn-primary"
                        style={{ width: '100%', height: 56, fontSize: '1rem', marginTop: 8 }}
                        disabled={loading}
                    >
                        {loading ? <div className="spinner" style={{ width: 20, height: 20 }} /> : "Log In"}
                    </button>
                </form>

                <div style={{ textAlign: 'center', marginTop: 24 }}>
                    <Link to="/" style={{ color: 'var(--text-dim)', fontSize: '0.85rem', textDecoration: 'none' }}>
                        ← Return to app
                    </Link>
                </div>
            </div>
        </div>
    );
}

export default function AdminDashboard() {
    const [authed, setAuthed] = useState(() => sessionStorage.getItem("admin_auth") === "true");
    const [pending, setPending] = useState([]);
    const [stats, setStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [verifying, setVerifying] = useState(null);
    const [comment, setComment] = useState("");

    useEffect(() => { if (authed) load(); }, [authed]);

    async function load() {
        try {
            const [s, p] = await Promise.all([api.getAdminStats(), api.getPendingLogs()]);
            setStats(s);
            setPending(p);
        } catch (e) {
            setError(e.message);
        } finally {
            setLoading(false);
        }
    }

    if (!authed) return <AdminLogin onLogin={() => setAuthed(true)} />;

    async function handleVerify(logId, status) {
        setVerifying(logId);
        try {
            await api.verifyLog(logId, status, comment);
            setComment("");
            await load();
        } catch (e) {
            alert(e.message);
        } finally {
            setVerifying(null);
        }
    }

    if (loading) return <div className="page"><div className="container">Loading Dashboard...</div></div>;

    return (
        <div className="page container">
            <div className="hero" style={{ marginBottom: 60 }}>
                <h1 className="hero-title gradient-text">Admin Dashboard</h1>
                <p className="hero-subtitle">Review and verify habit logs.</p>
            </div>

            {stats && (
                <div className="stats-grid mb-40" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
                    <div className="stat-card">
                        <span className="stat-label">Submissions</span>
                        <span className="stat-value">{stats.total_logs}</span>
                    </div>
                    <div className="stat-card" style={{ borderLeft: '1px solid var(--border-md)', borderRight: '1px solid var(--border-md)' }}>
                        <span className="stat-label">Awaiting Review</span>
                        <span className="stat-value" style={{ color: 'var(--warning)' }}>{stats.pending_logs}</span>
                    </div>
                    <div className="stat-card">
                        <span className="stat-label">Success Rate</span>
                        <span className="stat-value" style={{ color: 'var(--success)' }}>
                            {stats.total_logs > 0 ? Math.round((stats.approved_logs / stats.total_logs) * 100) : 0}%
                        </span>
                    </div>
                </div>
            )}

            <div className="flex-between mb-32">
                <h2 className="section-title gradient-text">Logs to Review</h2>
                <Link to="/" className="btn btn-secondary" style={{ padding: '10px 24px', fontSize: '0.9rem' }}>← Exit Dashboard</Link>
            </div>

            {pending.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: '100px 40px' }}>
                    <div style={{ fontSize: '4rem', marginBottom: 24 }}>📡</div>
                    <h3 className="mb-24 gradient-text">The queue is empty.</h3>
                    <p className="hero-subtitle">All transmissions have been processed.</p>
                </div>
            ) : (
                <div className="flex-column" style={{ gap: 24 }}>
                    {pending.map(log => (
                        <div key={log.id} className="card animate-flow" style={{ background: 'var(--surface-high)', border: '1px solid var(--border-md)' }}>
                            <div className="flex-between mb-24">
                                <div>
                                    <span className="badge badge-draft" style={{ marginBottom: 8 }}>HABIT #{log.contract_id}</span>
                                    <h3 style={{ fontSize: '1.4rem' }}>Log for {log.completed_date}</h3>
                                </div>
                                <div className="status-badge status-pending">PENDING</div>
                            </div>

                            <div style={{ background: 'var(--bg)', padding: 24, borderRadius: 16, border: '1px solid var(--border-dim)', marginBottom: 32 }}>
                                <p style={{ fontSize: '1.1rem', fontStyle: 'italic', lineHeight: 1.6 }}>"{log.proof_text || "No descriptive proof provided."}"</p>
                            </div>

                            <div style={{ display: 'flex', gap: 16, alignItems: 'center' }}>
                                <div style={{ flex: 1 }}>
                                    <input
                                        className="form-input"
                                        placeholder="Add a note (optional)..."
                                        value={verifying === log.id ? comment : ""}
                                        onChange={(e) => {
                                            setVerifying(log.id);
                                            setComment(e.target.value);
                                        }}
                                        style={{ height: 56 }}
                                    />
                                </div>
                                <div style={{ display: 'flex', gap: 12 }}>
                                    <button
                                        className="btn btn-success"
                                        style={{ height: 56, padding: '0 32px' }}
                                        onClick={() => handleVerify(log.id, 'approved')}
                                        disabled={verifying === log.id && verifying !== log.id}
                                    >
                                        APPROVE
                                    </button>
                                    <button
                                        className="btn btn-danger"
                                        style={{ height: 56, padding: '0 32px' }}
                                        onClick={() => handleVerify(log.id, 'rejected')}
                                    >
                                        REJECT
                                    </button>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {error && <div className="alert alert-error" style={{ marginTop: 40 }}>⚠️ {error}</div>}
        </div>
    );
}
