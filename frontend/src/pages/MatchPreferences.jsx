import { useEffect, useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { api } from "../api.js";

export default function MatchPreferences() {
  const location = useLocation();
  const navigate = useNavigate();
  const text = location.state?.text || "";
  const [priority, setPriority] = useState("");
  const [priorities, setPriorities] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/meta")
      .then((meta) => setPriorities(meta.priorities))
      .catch((err) => setError(err.message));
  }, []);

  if (!text.trim()) return <Navigate to="/" replace />;

  const run = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const result = await api("/match", {
        method: "POST",
        body: { text, overrides: {}, priority: priority || null },
      });
      navigate("/results", { state: { result, text }, replace: false });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="matcher-page wizard-page">
      <header className="wizard-header">
        <button className="text-button wizard-back" onClick={() => navigate("/", { state: { text } })}>
          ← Edit business details
        </button>
        <span className="eyebrow">STEP 2 OF 2</span>
        <h1>Choose what matters most</h1>
        <p>This is optional. Skip it if you don’t have a preference.</p>
        <ol className="wizard-progress" aria-label="Matching steps">
          <li className="complete"><span>✓</span> Your business</li>
          <li className="current"><span>2</span> Preferences</li>
        </ol>
      </header>

      <section className="card matcher-card wizard-card">
        <div className="story-summary">
          <span className="eyebrow">YOUR BUSINESS DETAILS</span>
          <p>{text}</p>
        </div>
        <form onSubmit={run} className="stack-sm">
          <label className="field" htmlFor="priority">What matters most to you?</label>
          <select id="priority" value={priority} onChange={(event) => setPriority(event.target.value)}>
            <option value="">No preference</option>
            {priorities.map((item) => (
              <option key={item.value} value={item.value}>{item.label}</option>
            ))}
          </select>
          {error && <div className="alert alert-error" role="alert">{error}</div>}
          <button className="btn btn-primary btn-block matcher-submit" disabled={loading}>
            {loading ? "Checking schemes…" : "Show matching schemes"}
            {!loading && <span aria-hidden="true">→</span>}
          </button>
        </form>
      </section>
      <p className="privacy-note"><span aria-hidden="true">✓</span> You can review each match and confirm details with its official source.</p>
    </div>
  );
}
