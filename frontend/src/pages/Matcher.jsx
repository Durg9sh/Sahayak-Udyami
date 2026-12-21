import { useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { api, inr } from "../api.js";
import SchemeCard from "../components/SchemeCard.jsx";
import CompareTable from "../components/CompareTable.jsx";

const EXAMPLES = [
  "I am a 34 year old woman from Maharashtra, SC category. I want to start a small garment manufacturing unit. My family income is 2 lakh per year and I need a loan of ₹15 lakh. I want the lowest interest.",
  "I sell vegetables from a cart (street vendor). I am 41 years old. I need about ₹20,000 as working capital, quick and easy process.",
  "मैं एक महिला हूँ, अनुसूचित जाति, उम्र 29 साल, सिलाई का काम करती हूँ, कम ब्याज चाहिए",
];

const PROFILE_LABELS = {
  category: "Category",
  gender: "Gender",
  age: "Age",
  state: "State",
  sector: "Business type",
  stage: "Stage",
  family_income: "Family income",
  funding_need: "Funding need",
  area_type: "Area",
};

function profileValue(k, v) {
  if (k === "family_income" || k === "funding_need") return inr(v);
  return String(v).replace("_", " ");
}

export default function Matcher() {
  const location = useLocation();
  const [text, setText] = useState(location.state?.text || "");
  const [priority, setPriority] = useState("");
  const [priorities, setPriorities] = useState([]);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [tab, setTab] = useState("eligible");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [listening, setListening] = useState(false);
  const [voiceLang, setVoiceLang] = useState("en-IN");
  const recogRef = useRef(null);

  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;

  useEffect(() => {
    api("/meta")
      .then((m) => setPriorities(m.priorities))
      .catch(() => {});
  }, []);

  const run = async (overrides = {}) => {
    setError("");
    setLoading(true);
    try {
      const data = await api("/match", {
        method: "POST",
        body: { text, overrides, priority: priority || null },
      });
      setResult(data);
      if (data.summary.eligible === 0 && data.summary.needs_info > 0) setTab("needs_info");
      else setTab("eligible");
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const submit = (e) => {
    e.preventDefault();
    setAnswers({});
    run({});
  };

  const submitAnswers = (e) => {
    e.preventDefault();
    const clean = {};
    Object.entries(answers).forEach(([k, v]) => {
      if (v !== "" && v !== undefined) clean[k] = v;
    });
    // keep earlier answers too, so the profile keeps growing
    run({ ...(result?.profile || {}), ...clean });
  };

  const toggleMic = () => {
    if (!SpeechRec) return;
    if (listening) {
      recogRef.current?.stop();
      return;
    }
    const rec = new SpeechRec();
    rec.lang = voiceLang;
    rec.interimResults = false;
    rec.onresult = (ev) => {
      const said = ev.results[0][0].transcript;
      setText((t) => (t ? t + " " : "") + said);
    };
    rec.onend = () => setListening(false);
    rec.onerror = () => setListening(false);
    recogRef.current = rec;
    setListening(true);
    rec.start();
  };

  const profileEntries = result ? Object.entries(result.profile).filter(([k]) => PROFILE_LABELS[k]) : [];
  const counts = result?.summary;

  return (
    <div className="stack">
      <section className="card">
        <h2>Tell us about your business</h2>
        <p className="muted">
          Write in simple English, Hindi or Hinglish. Mention things like your category, age, state, the business you
          want to do, how much money you need and what matters most to you.
        </p>
        <form onSubmit={submit} className="stack-sm">
          <textarea
            rows={5}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Example: I am a 34 year old woman from Maharashtra, SC category. I want to start a small garment unit and need ₹15 lakh…"
            maxLength={4000}
          />
          <div className="row wrap">
            <label className="field inline">
              What matters most?
              <select value={priority} onChange={(e) => setPriority(e.target.value)}>
                <option value="">Let AI decide from my text</option>
                {priorities.map((p) => (
                  <option key={p.value} value={p.value}>
                    {p.label}
                  </option>
                ))}
              </select>
            </label>
            {SpeechRec && (
              <div className="row">
                <select value={voiceLang} onChange={(e) => setVoiceLang(e.target.value)} aria-label="Voice language">
                  <option value="en-IN">English (India)</option>
                  <option value="hi-IN">हिन्दी</option>
                </select>
                <button type="button" className={`btn btn-ghost ${listening ? "listening" : ""}`} onClick={toggleMic}>
                  {listening ? "● Listening… tap to stop" : "🎤 Speak"}
                </button>
              </div>
            )}
            <button className="btn btn-primary push-right" disabled={loading || !text.trim()}>
              {loading ? "Finding schemes…" : "Find my schemes"}
            </button>
          </div>
        </form>
        <details className="examples">
          <summary>Need an example?</summary>
          <div className="stack-sm">
            {EXAMPLES.map((ex) => (
              <button type="button" key={ex} className="example" onClick={() => setText(ex)}>
                {ex}
              </button>
            ))}
          </div>
        </details>
        {error && <div className="alert alert-error">{error}</div>}
      </section>

      {loading && (
        <section className="card" aria-live="polite" aria-busy="true">
          <div className="skeleton skel-line" style={{ width: "55%" }} />
          <div className="skeleton skel-line" style={{ width: "40%" }} />
          <div className="grid-2" style={{ marginTop: "0.75rem" }}>
            <div className="skeleton skel-card" />
            <div className="skeleton skel-card" />
          </div>
          <p className="hint center" style={{ marginTop: "0.75rem" }}>Checking every scheme…</p>
        </section>
      )}

      {result && (
        <>
          <section className="card">
            <h3>What we understood about you</h3>
            {profileEntries.length ? (
              <div className="chips">
                {profileEntries.map(([k, v]) => (
                  <span className="chip" key={k}>
                    <small>{PROFILE_LABELS[k]}</small> {profileValue(k, v)}
                  </span>
                ))}
                <span className="chip chip-accent">
                  <small>Priority</small> {result.priority_label}
                </span>
              </div>
            ) : (
              <p className="muted">We could not pick out any details yet. Try adding more information above.</p>
            )}
            <p className="hint">
              Understood by {result.profile_source.startsWith("llm") ? "AI language model" : "keyword parser"}
              {result.profile_source.endsWith("+user") ? " and your answers" : ""}. Eligibility itself is checked by fixed
              rules, never guessed by AI.
            </p>
            <div className="alert alert-headline">{result.summary.headline}</div>
          </section>

          {result.missing_fields.length > 0 && (
            <form className="card" onSubmit={submitAnswers}>
              <h3>A few quick questions</h3>
              <p className="muted">We do not guess. Answer what you know and we will re-check every scheme.</p>
              <div className="grid-2">
                {result.missing_fields.map((m) => (
                  <label className="field" key={m.field}>
                    {m.question}
                    {m.type === "choice" ? (
                      <select
                        value={answers[m.field] || ""}
                        onChange={(e) => setAnswers({ ...answers, [m.field]: e.target.value })}
                      >
                        <option value="">I am not sure / skip</option>
                        {m.options.map((o) => (
                          <option key={o} value={o}>
                            {o.replace("_", " ")}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        type="number"
                        min="0"
                        value={answers[m.field] || ""}
                        onChange={(e) => setAnswers({ ...answers, [m.field]: e.target.value })}
                      />
                    )}
                  </label>
                ))}
              </div>
              <button className="btn btn-primary" disabled={loading}>
                {loading ? "Re-checking…" : "Update my results"}
              </button>
            </form>
          )}

          <div className="tabs tabs-lg">
            <button className={tab === "eligible" ? "tab active" : "tab"} onClick={() => setTab("eligible")}>
              Recommended <b>{counts.eligible}</b>
            </button>
            <button className={tab === "needs_info" ? "tab active" : "tab"} onClick={() => setTab("needs_info")}>
              Need more info <b>{counts.needs_info}</b>
            </button>
            <button className={tab === "not_eligible" ? "tab active" : "tab"} onClick={() => setTab("not_eligible")}>
              Not a match <b>{counts.not_eligible}</b>
            </button>
          </div>

          {tab === "eligible" && (
            <>
              {result.eligible.length === 0 && (
                <div className="card muted">No confirmed matches yet. Check the other tabs to see what is missing.</div>
              )}
              <CompareTable items={result.eligible} />
              {result.eligible.map((s) => (
                <SchemeCard key={s.code} s={s} mode="eligible" />
              ))}
            </>
          )}
          {tab === "needs_info" && (
            <>
              {result.needs_info.length === 0 && <div className="card muted">Nothing is waiting on more information.</div>}
              {result.needs_info.map((s) => (
                <SchemeCard key={s.code} s={s} mode="needs_info" />
              ))}
            </>
          )}
          {tab === "not_eligible" &&
            result.not_eligible.map((s) => <SchemeCard key={s.code} s={s} mode="not_eligible" />)}
        </>
      )}
    </div>
  );
}
