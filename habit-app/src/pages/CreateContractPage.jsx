import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client";

export default function CreateContractPage() {
    const navigate = useNavigate();
    const [loading, setLoading] = useState(false);
    const [suggestionLoading, setSuggestionLoading] = useState(false);
    const [aiSuggestion, setAiSuggestion] = useState(null);

    const [form, setForm] = useState({
        title: "",
        description: "",
        start_date: new Date().toISOString().split("T")[0],
        end_date: new Date(Date.now() + 30 * 86400000).toISOString().split("T")[0],
        required_frequency_per_week: 5,
        stake_amount: 100
    });

    const getAiSuggestion = async () => {
        if (!form.title) return;
        setSuggestionLoading(true);
        try {
            const data = await api.recommend(form.title);
            setAiSuggestion(data);
        } catch (err) {
            console.error(err);
        } finally {
            setSuggestionLoading(false);
        }
    };

    const applyAiSuggestion = () => {
        if (!aiSuggestion) return;
        setForm({
            ...form,
            title: aiSuggestion.title,
            description: aiSuggestion.description,
            required_frequency_per_week: aiSuggestion.frequency,
        });
        setAiSuggestion(null);
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            const res = await api.createContract(form);
            navigate(`/contracts/${res.id}`);
        } catch (err) {
            alert(err.message);
        } finally {
            setLoading(false);
        }
    };

    const calculateTotalTarget = () => {
        const start = new Date(form.start_date);
        const end = new Date(form.end_date);
        const weeks = Math.ceil((end - start) / (7 * 24 * 60 * 60 * 1000));
        return Math.max(0, weeks * form.required_frequency_per_week);
    };

    const totalTarget = calculateTotalTarget();
    const durationWeeks = Math.ceil((new Date(form.end_date) - new Date(form.start_date)) / (7 * 24 * 60 * 60 * 1000));

    return (
        <div className="page container">
            <div className="hero" style={{ marginBottom: "60px" }}>
                <h1 className="hero-title gradient-text">New Habit Plan</h1>
                <p className="hero-subtitle">Set your goal and choose your stake. AI can help you refine the details.</p>
            </div>

            <div className="card" style={{ maxWidth: "800px", margin: "0 auto" }}>
                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label className="form-label">What's the goal?</label>
                        <div style={{ display: "flex", gap: "16px" }}>
                            <input
                                className="form-input"
                                placeholder="e.g., Code for 3 hours, Study for UPSC, No junk food..."
                                value={form.title}
                                onChange={(e) => setForm({ ...form, title: e.target.value })}
                                required
                            />
                            <button
                                type="button"
                                className="btn btn-primary"
                                onClick={getAiSuggestion}
                                disabled={suggestionLoading || !form.title}
                                style={{ flexShrink: 0, padding: "12px 24px" }}
                            >
                                {suggestionLoading ? <div className="spinner" style={{ width: 16, height: 16 }} /> : "🪄 Optimize with AI"}
                            </button>
                        </div>
                    </div>

                    {aiSuggestion && (
                        <div className="ai-suggestion animate-flow" style={{ background: 'var(--accent-dim)', padding: 24, borderRadius: 20, border: '1px solid var(--accent-bright)', marginBottom: 32 }}>
                            <div className="flex-between mb-12">
                                <h4 className="accent-text">AI Suggestion</h4>
                                <span className="badge badge-active">RECOMMENDED</span>
                            </div>
                            <p style={{ fontSize: "1rem", color: 'white', marginBottom: "20px" }}>
                                <strong>{aiSuggestion.title}</strong>: {aiSuggestion.description}
                            </p>
                            <button type="button" className="btn btn-primary" style={{ padding: "10px 20px", fontSize: "0.85rem" }} onClick={applyAiSuggestion}>
                                Use This Plan
                            </button>
                        </div>
                    )}

                    <div className="form-group">
                        <label className="form-label">Context & Rules (Optional)</label>
                        <textarea
                            className="form-textarea"
                            placeholder="Detail exactly what counts as a 'win'..."
                            rows="2"
                            value={form.description}
                            onChange={(e) => setForm({ ...form, description: e.target.value })}
                        />
                    </div>

                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, marginBottom: 32 }}>
                        <div className="form-group" style={{ marginBottom: 0 }}>
                            <label className="form-label">Start Date</label>
                            <input
                                type="date"
                                className="form-input"
                                value={form.start_date}
                                onChange={(e) => setForm({ ...form, start_date: e.target.value })}
                                required
                            />
                        </div>
                        <div className="form-group" style={{ marginBottom: 0 }}>
                            <label className="form-label">End Date</label>
                            <input
                                type="date"
                                className="form-input"
                                value={form.end_date}
                                onChange={(e) => setForm({ ...form, end_date: e.target.value })}
                                required
                            />
                        </div>
                    </div>

                    <div className="form-group" style={{ background: 'rgba(255,255,255,0.03)', padding: 24, borderRadius: 20, border: '1px solid var(--border-md)' }}>
                        <label className="form-label flex-between">
                            Goal Frequency <span>{form.required_frequency_per_week} days/week</span>
                        </label>
                        <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
                            {[3, 4, 5, 6, 7].map(freq => (
                                <button
                                    key={freq}
                                    type="button"
                                    className={`btn ${form.required_frequency_per_week === freq ? 'btn-primary' : 'btn-secondary'}`}
                                    style={{ flex: 1, padding: '12px 0', fontSize: '0.9rem' }}
                                    onClick={() => setForm({ ...form, required_frequency_per_week: freq })}
                                >
                                    {freq}d
                                </button>
                            ))}
                        </div>
                        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                            {form.required_frequency_per_week >= 6 ? "🔥 Hardcore level. Maximum discipline required." :
                                form.required_frequency_per_week >= 5 ? "⚡ Solid growth trajectory." : "🌱 Casual pace."}
                        </p>
                    </div>

                    <div style={{ background: 'var(--surface-high)', padding: 32, borderRadius: 24, border: '1px solid var(--border-bright)', marginBottom: 32 }}>
                        <h4 className="mb-24 gradient-text" style={{ fontSize: '1.2rem' }}>Plan Summary</h4>
                        <div className="stats-grid" style={{ gridTemplateColumns: '1fr 1fr 1fr', gap: 16, marginBottom: 0 }}>
                            <div className="stat-card" style={{ background: 'transparent', border: 'none', padding: 0 }}>
                                <span className="stat-label">Duration</span>
                                <span className="stat-value" style={{ fontSize: '1.5rem' }}>{durationWeeks} Weeks</span>
                            </div>
                            <div className="stat-card" style={{ background: 'transparent', border: 'none', padding: 0 }}>
                                <span className="stat-label">Total Logs</span>
                                <span className="stat-value" style={{ fontSize: '1.5rem', color: 'var(--accent-primary)' }}>{totalTarget} Days</span>
                            </div>
                            <div className="stat-card" style={{ background: 'transparent', border: 'none', padding: 0, borderLeft: '1px solid var(--border-md)' }}>
                                <span className="stat-label">Min. Stake</span>
                                <span className="stat-value" style={{ fontSize: '1.5rem', color: 'var(--success)' }}>₹{form.stake_amount}</span>
                            </div>
                        </div>
                    </div>

                    <div className="form-group">
                        <label className="form-label">Adjust Your Stake (INR)</label>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                            <input
                                type="range"
                                min="100"
                                max="5000"
                                step="100"
                                style={{ flex: 1, accentColor: 'var(--accent-primary)' }}
                                value={form.stake_amount}
                                onChange={(e) => setForm({ ...form, stake_amount: parseInt(e.target.value) })}
                            />
                            <div style={{
                                background: 'var(--accent-dim)',
                                padding: '12px 24px',
                                borderRadius: 12,
                                border: '1px solid var(--accent-primary)',
                                minWidth: 120,
                                textAlign: 'center',
                                fontWeight: 800,
                                fontSize: '1.2rem'
                            }}>
                                ₹{form.stake_amount}
                            </div>
                        </div>
                    </div>

                    <button type="submit" className="btn btn-primary" style={{ width: "100%", height: 64, fontSize: '1.2rem' }} disabled={loading}>
                        {loading ? <div className="spinner" style={{ width: 20, height: 20 }} /> : "Create My Habit"}
                    </button>
                </form>
            </div>
        </div>
    );
}
