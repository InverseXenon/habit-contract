import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import StatusBadge from "../components/StatusBadge";

export default function HomePage() {
    const [contracts, setContracts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [deleting, setDeleting] = useState(null);

    useEffect(() => { load(); }, []);

    async function load() {
        try {
            const data = await api.listContracts();
            setContracts(data);
        } catch (e) {
            setError(e.message);
        } finally {
            setLoading(false);
        }
    }

    async function handleDelete(id) {
        if (!confirm("Delete this habit plan?")) return;
        setDeleting(id);
        try {
            await api.deleteContract(id);
            setContracts(c => c.filter(x => x.id !== id));
        } catch (e) {
            setError(e.message);
        } finally {
            setDeleting(null);
        }
    }

    if (loading) return (
        <div className="page">
            <div className="container" style={{ display: "flex", justifyContent: "center", paddingTop: 120 }}>
                <div className="spinner" style={{ width: 44, height: 44, borderWidth: 3 }} />
            </div>
        </div>
    );

    const stats = {
        active: contracts.filter(c => c.status === "ACTIVE").length,
        totalStake: contracts.reduce((sum, c) => sum + (c.is_paid ? c.stake_amount : 0), 0),
        completed: contracts.filter(c => c.status === "COMPLETED").length
    };

    return (
        <div className="page container">
            {/* Premium Stats Hero */}
            <div className="hero" style={{ marginBottom: 80 }}>
                <h1 className="hero-title animate-float">
                    Build a <span className="accent-text">Better Habit.</span>
                </h1>
                <p className="hero-subtitle">
                    The simple way to stay consistent and reach your goals.
                    Stake some money, stay focused, and get results.
                </p>

                <div className="stats-grid" style={{ maxWidth: 800, margin: '0 auto 40px', gridTemplateColumns: 'repeat(3, 1fr)' }}>
                    <div className="stat-card">
                        <span className="stat-label">Active Habits</span>
                        <span className="stat-value">{stats.active}</span>
                    </div>
                    <div className="stat-card" style={{ borderLeft: '1px solid var(--border-md)', borderRight: '1px solid var(--border-md)' }}>
                        <span className="stat-label">Total Staked</span>
                        <span className="stat-value" style={{ color: 'var(--success)' }}>₹{stats.totalStake}</span>
                    </div>
                    <div className="stat-card">
                        <span className="stat-label">Goals Finished</span>
                        <span className="stat-value">{stats.completed}</span>
                    </div>
                </div>

                <div className="flex-center" style={{ display: 'flex', justifyContent: 'center' }}>
                    <Link to="/create" className="btn btn-primary" style={{ padding: '18px 48px', fontSize: '1.2rem' }}>
                        Start a New Habit
                    </Link>
                </div>
            </div>

            {error && <div className="alert alert-error" style={{ marginBottom: 40 }}>⚠️ {error}</div>}

            <div className="flex-between mb-32">
                <h2 className="section-title gradient-text">Your Habits</h2>
                <div className="badge badge-draft">{contracts.length} TOTAL PLANS</div>
            </div>

            {contracts.length === 0 ? (
                <div className="card" style={{ textAlign: 'center', padding: '100px 40px' }}>
                    <div style={{ fontSize: '4rem', marginBottom: 24 }}>🏮</div>
                    <h3 className="mb-24 gradient-text">The path is currently empty.</h3>
                    <p className="hero-subtitle">
                        Every legend starts with a single protocol. Create yours now.
                    </p>
                    <Link to="/create" className="btn btn-primary">Begin Your First Plan</Link>
                </div>
            ) : (
                <div className="contract-grid">
                    {contracts.map(c => {
                        const progress = c.summary?.completion_percentage || 0;
                        return (
                            <div key={c.id} className="card" style={{ display: 'flex', flexDirection: 'column' }}>
                                <div className="flex-between mb-24">
                                    <StatusBadge status={c.status} />
                                    {c.stake_amount > 0 && (
                                        <div style={{ color: c.is_paid ? 'var(--success)' : 'var(--text-secondary)', fontWeight: 800, fontSize: '0.9rem' }}>
                                            {c.is_paid ? `🛡️ ₹${c.stake_amount} STAKED` : `⚠️ ₹${c.stake_amount} UNPAID`}
                                        </div>
                                    )}
                                </div>
                                <h3 className="mb-12" style={{ fontSize: '1.5rem', letterSpacing: '-0.02em' }}>{c.title}</h3>
                                {c.description && (
                                    <p className="student-label" style={{ minHeight: 48, marginBottom: 24, fontSize: '0.95rem' }}>
                                        {c.description}
                                    </p>
                                )}

                                {c.status === "ACTIVE" && (
                                    <div className="mb-24">
                                        <div className="flex-between mb-8" style={{ fontSize: '0.8rem', fontWeight: 700 }}>
                                            <span style={{ color: 'var(--text-secondary)' }}>PROGRESS</span>
                                            <span className="accent-text">{progress}%</span>
                                        </div>
                                        <div className="progress-container" style={{ margin: 0, height: 8 }}>
                                            <div className="progress-fill" style={{ width: `${progress}%` }} />
                                        </div>
                                    </div>
                                )}

                                <div style={{ marginTop: "auto", paddingTop: 24, borderTop: '1px solid var(--border-dim)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                    <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 700 }}>
                                        {c.required_frequency_per_week} DAYS / WEEK
                                    </div>
                                    <div style={{ display: 'flex', gap: 12 }}>
                                        <button
                                            className="btn btn-danger"
                                            style={{ padding: 0, width: 44, height: 44, borderRadius: 12 }}
                                            onClick={() => handleDelete(c.id)}
                                            disabled={deleting === c.id}
                                        >
                                            {deleting === c.id ? <div className="spinner" style={{ width: 16, height: 16 }} /> : "🗑"}
                                        </button>
                                        <Link to={`/contracts/${c.id}`} className="btn btn-secondary" style={{ padding: '10px 20px', fontSize: '0.9rem' }}>
                                            DETAILS →
                                        </Link>
                                    </div>
                                </div>
                            </div>
                        );
                    })}
                </div>
            )}
        </div>
    );
}
