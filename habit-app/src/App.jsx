import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Link } from "react-router-dom";
import HomePage from "./pages/HomePage";
import CreateContractPage from "./pages/CreateContractPage";
import ContractDetailPage from "./pages/ContractDetailPage";
import AdminDashboard from "./pages/AdminDashboard";

function Navbar() {
  return (
    <nav className="navbar">
      <div className="container">
        <Link to="/" className="nav-brand">
          <span className="accent-text">🎯 Habit</span>Contract
        </Link>
        <div className="nav-links">
          <Link to="/" className="nav-link">Dashboard</Link>
          <Link to="/create" className="nav-link">+ New Contract</Link>
          <Link to="/admin" className="nav-link" style={{ color: 'var(--accent-secondary)' }}>Admin</Link>
        </div>
      </div>
    </nav>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/create" element={<CreateContractPage />} />
        <Route path="/contracts/:id" element={<ContractDetailPage />} />
        <Route path="/admin" element={<AdminDashboard />} />
        <Route path="*" element={
          <div className="page">
            <div className="container empty-state">
              <div className="empty-state-icon">404</div>
              <p>Page not found.</p>
              <Link to="/" className="btn btn-primary">Go Home</Link>
            </div>
          </div>
        } />
      </Routes>
    </BrowserRouter>
  );
}
