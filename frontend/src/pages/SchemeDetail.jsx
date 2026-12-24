import { Link, Navigate, useLocation } from "react-router-dom";
import { useState } from "react";
import SchemeCard from "../components/SchemeCard.jsx";

const TABS = [
  ["why", "Why it matches"],
  ["money", "Money"],
  ["documents", "Documents"],
  ["apply", "How to apply"],
];

function VerificationBadge({ scheme }) {
  if (scheme.verification === "verified") return <span className="badge badge-green">Verified</span>;
  if (scheme.verification === "stale") return <span className="badge badge-amber">Needs re-check</span>;
  return <span className="badge badge-grey">Not verified</span>;
}

export default function SchemeDetail() {
  const location = useLocation();
  const { scheme, mode, result, text } = location.state || {};
  const [activeTab, setActiveTab] = useState("why");
  if (!scheme) return <Navigate to="/" replace />;

  return (
    <div className="scheme-detail-page">
      <header className="card scheme-title-card">
        <div className="scheme-title-row">
          <div className="detail-title-main">
            <Link className="detail-back-link" to="/results" state={{ result, text }} aria-label="Back to your matches">←</Link>
            <div className="detail-title-copy">
              <span className="eyebrow">SCHEME DETAILS</span>
              <h1>{scheme.name}</h1>
            </div>
          </div>
          {mode !== "not_eligible" && (
            <div className="score score-compact" aria-label={`${scheme.score} fit score`}>
              <strong>{scheme.score}</strong><span>fit</span>
            </div>
          )}
        </div>
        <p className="scheme-authority">{scheme.authority}</p>
        <div className="badges">
          <VerificationBadge scheme={scheme} />
          <span className="badge badge-grey">Record v{scheme.version}</span>
        </div>
      </header>
      <nav className="scheme-tabs" role="tablist" aria-label="Scheme information">
        {TABS.map(([id, label]) => (
          <button
            type="button"
            role="tab"
            id={`scheme-tab-${id}`}
            aria-controls={`scheme-panel-${id}`}
            aria-selected={activeTab === id}
            className={activeTab === id ? "scheme-tab active" : "scheme-tab"}
            key={id}
            onClick={() => setActiveTab(id)}
          >
            {label}
          </button>
        ))}
      </nav>
      <SchemeCard s={scheme} mode={mode} section={activeTab} />
    </div>
  );
}
