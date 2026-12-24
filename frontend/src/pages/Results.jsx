import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { api, inr } from "../api.js";

const PROFILE_LABELS = {
  category: "Category",
  gender: "Gender",
  age: "Age",
  state: "State",
  sector: "Business",
  stage: "Stage",
  family_income: "Family income",
  funding_need: "Funding needed",
  area_type: "Area",
};

function profileValue(key, value) {
  if (key === "family_income" || key === "funding_need") return inr(value);
  return String(value).replaceAll("_", " ");
}

export default function Results() {
  const location = useLocation();
  const navigate = useNavigate();
  const initial = location.state?.result;
  const [result, setResult] = useState(initial);
  const [answers, setAnswers] = useState({});
  const [tab, setTab] = useState(initial?.summary.eligible ? "eligible" : "needs_info");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  if (!result) return <Navigate to="/" replace />;

  const updateResults = async (event) => {
    event.preventDefault();
    setError("");
    setLoading(true);
    const clean = Object.fromEntries(Object.entries(answers).filter(([, value]) => value !== "" && value !== undefined));
    try {
      const updated = await api("/match", {
        method: "POST",
        body: { text: location.state?.text || "", overrides: { ...result.profile, ...clean }, priority: result.priority },
      });
      setResult(updated);
      setAnswers({});
      navigate("/results", { state: { result: updated, text: location.state?.text || "" }, replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const profileEntries = Object.entries(result.profile).filter(([key]) => PROFILE_LABELS[key]);
  const groups = [
    ["eligible", "Recommended", result.eligible],
    ["needs_info", "Need more info", result.needs_info],
    ["not_eligible", "Not a match", result.not_eligible],
  ];
  const current = groups.find(([key]) => key === tab);

  return (
    <div className="results-page stack">
      <div className="results-topline">
        <button className="text-button" onClick={() => navigate("/", { state: { text: location.state?.text || "" } })}>
          ← Edit your details
        </button>
        <span className="eyebrow">YOUR RESULTS</span>
      </div>

      <section className="card results-summary">
        <div className="results-summary-head">
          <div>
            <span className="eyebrow">SCHEME MATCH SUMMARY</span>
            <h1>{result.summary.headline}</h1>
          </div>
          <div className="summary-number">
            <strong>{result.summary.eligible}</strong>
            <span>possible matches</span>
          </div>
        </div>
        <div className="chips">
          {profileEntries.map(([key, value]) => (
            <span className="chip" key={key}><small>{PROFILE_LABELS[key]}</small> {profileValue(key, value)}</span>
          ))}
          <span className="chip chip-accent"><small>Priority</small> {result.priority_label}</span>
        </div>
        <p className="hint">
          Eligibility is checked by fixed rules, never guessed by AI. Records may be unverified; confirm details with the official scheme source.
        </p>
      </section>

      {result.missing_fields.length > 0 && (
        <form className="card followup-card" onSubmit={updateResults}>
          <div className="matcher-step">
            <span>02</span>
            <div>
              <h2>Improve your matches</h2>
              <p className="muted">A few optional answers can help confirm more schemes.</p>
            </div>
          </div>
          <div className="grid-2">
            {result.missing_fields.map((field) => (
              <label className="field" key={field.field}>
                {field.question}
                {field.type === "choice" ? (
                  <select value={answers[field.field] || ""} onChange={(event) => setAnswers({ ...answers, [field.field]: event.target.value })}>
                    <option value="">Skip / not sure</option>
                    {field.options.map((option) => <option key={option} value={option}>{option.replaceAll("_", " ")}</option>)}
                  </select>
                ) : (
                  <input type="number" min="0" value={answers[field.field] || ""} onChange={(event) => setAnswers({ ...answers, [field.field]: event.target.value })} />
                )}
              </label>
            ))}
          </div>
          {error && <div className="alert alert-error" role="alert">{error}</div>}
          <button className="btn btn-primary" disabled={loading}>
            {loading ? "Checking again…" : "Update results"}
          </button>
        </form>
      )}

      <section className="results-list">
        <div className="result-tabs" role="tablist" aria-label="Filter scheme matches">
          {groups.map(([key, label, items]) => (
            <button
              type="button"
              role="tab"
              aria-selected={tab === key}
              className={tab === key ? "result-tab active" : "result-tab"}
              key={key}
              onClick={() => setTab(key)}
            >
              <span>{label}</span><b>{items.length}</b>
            </button>
          ))}
        </div>

        <div className="result-cards">
          {current[2].length === 0 ? (
            <div className="card empty-state">No schemes in this section yet.</div>
          ) : current[2].map((scheme) => (
            <article className={`result-card result-card-${tab}`} key={scheme.code}>
              <div className="result-card-body">
                <div>
                  {tab === "eligible" && <span className="rank">#{scheme.rank} best fit</span>}
                  <h2>{scheme.name}</h2>
                  <p className="muted">{scheme.authority}</p>
                </div>
                {tab !== "not_eligible" && <span className="score score-compact"><strong>{scheme.score}</strong><span>fit</span></span>}
              </div>
              <p>{scheme.benefit_summary || scheme.description}</p>
              <div className="badges">
                <span className={`badge ${scheme.verification === "verified" ? "badge-green" : "badge-amber"}`}>
                  {scheme.verification === "verified" ? "Verified" : "Verify details"}
                </span>
                {tab === "needs_info" && <span className="badge badge-grey">Needs: {scheme.unknown_fields.map((v) => v.replaceAll("_", " ")).join(", ")}</span>}
              </div>
              {tab === "not_eligible" && scheme.why_not?.length > 0 && (
                <p className="hint result-reason">{scheme.why_not[0]}</p>
              )}
              <Link
                className="btn btn-ghost result-card-link"
                to={`/schemes/${encodeURIComponent(scheme.code)}`}
                state={{ scheme, mode: tab, result, text: location.state?.text || "" }}
              >
                {tab === "not_eligible" ? "See why" : "View scheme details"} <span aria-hidden="true">→</span>
              </Link>
            </article>
          ))}
        </div>
      </section>
      <p className="privacy-note">Confirm current terms and eligibility with the official scheme source before applying.</p>
    </div>
  );
}
