import { useEffect, useState } from "react";
import { api } from "../../api.js";

const BLANK = {
  id: null,
  code: "",
  name: "",
  authority: "",
  description: "",
  benefit_summary: "",
  source_url: "",
  is_active: true,
  rulesText: '[\n  {"field": "age", "op": "gte", "value": 18, "label": "Age 18 years or above", "fail_msg": "You must be at least 18 years old."}\n]',
  documentsText: "Aadhaar card\nPAN card\nBank account details",
  channel: "",
  portal_url: "",
  stepsText: "",
  loan_type: "",
  min_amount: "",
  max_amount: "",
  subsidy_pct: "",
  interest_rate_pct: "",
  interest_note: "",
  repayment: "",
  collateral_free: false,
  collateral_note: "",
  assistance: "",
  ease: 3,
  indicative: true,
};

function toForm(s) {
  const f = s.financial || {};
  const a = s.how_to_apply || {};
  return {
    id: s.id,
    code: s.code,
    name: s.name,
    authority: s.authority || "",
    description: s.description || "",
    benefit_summary: s.benefit_summary || "",
    source_url: s.source_url || "",
    is_active: s.is_active,
    rulesText: JSON.stringify(s.rules || [], null, 2),
    documentsText: (s.documents || []).join("\n"),
    channel: a.channel || "",
    portal_url: a.portal_url || "",
    stepsText: (a.steps || []).join("\n"),
    loan_type: f.loan_type || "",
    min_amount: f.min_amount ?? "",
    max_amount: f.max_amount ?? "",
    subsidy_pct: f.subsidy_pct ?? "",
    interest_rate_pct: f.interest_rate_pct ?? "",
    interest_note: f.interest_note || "",
    repayment: f.repayment || "",
    collateral_free: Boolean(f.collateral_free),
    collateral_note: f.collateral_note || "",
    assistance: f.assistance || "",
    ease: f.ease ?? 3,
    indicative: f.indicative !== false,
  };
}

const num = (v) => (v === "" || v === null || v === undefined ? null : Number(v));
const lines = (t) => t.split("\n").map((x) => x.trim()).filter(Boolean);

function toPayload(f) {
  let rules;
  try {
    rules = JSON.parse(f.rulesText || "[]");
  } catch {
    throw new Error("Eligibility rules are not valid JSON. Check commas and quotes.");
  }
  return {
    code: f.code.trim(),
    name: f.name.trim(),
    authority: f.authority,
    description: f.description,
    benefit_summary: f.benefit_summary,
    source_url: f.source_url,
    is_active: f.is_active,
    rules,
    documents: lines(f.documentsText),
    how_to_apply: { channel: f.channel, portal_url: f.portal_url, steps: lines(f.stepsText) },
    financial: {
      loan_type: f.loan_type,
      min_amount: num(f.min_amount) ?? 0,
      max_amount: num(f.max_amount) ?? 0,
      subsidy_pct: num(f.subsidy_pct) ?? 0,
      interest_rate_pct: num(f.interest_rate_pct),
      interest_note: f.interest_note,
      repayment: f.repayment,
      collateral_free: f.collateral_free,
      collateral_note: f.collateral_note,
      assistance: f.assistance,
      ease: num(f.ease) ?? 3,
      indicative: f.indicative,
    },
  };
}

function VerifyBadge({ s }) {
  if (s.verification === "verified") return <span className="badge badge-green">Verified {s.last_verified}</span>;
  if (s.verification === "stale") return <span className="badge badge-amber">Stale ({s.last_verified})</span>;
  return <span className="badge badge-grey">Unverified</span>;
}

function Editor({ initial, onCancel, onSaved }) {
  const [f, setF] = useState(initial);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.type === "checkbox" ? e.target.checked : e.target.value });

  const save = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const payload = toPayload(f);
      if (f.id) await api(`/admin/schemes/${f.id}`, { method: "PUT", body: payload });
      else await api("/admin/schemes", { method: "POST", body: payload });
      onSaved();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card stack" onSubmit={save}>
      <div className="row between">
        <h3>{f.id ? `Edit scheme: ${initial.name}` : "Add a new scheme"}</h3>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
      {f.id && (
        <div className="alert alert-info">
          Saving creates a new version of this record and resets it to “unverified”. Verify it again against the
          official source afterwards.
        </div>
      )}

      <div className="grid-2">
        <label className="field">
          Scheme code (unique)
          <input value={f.code} onChange={set("code")} required placeholder="e.g. NEW_SCHEME" />
        </label>
        <label className="field">
          Name
          <input value={f.name} onChange={set("name")} required />
        </label>
        <label className="field">
          Authority / department
          <input value={f.authority} onChange={set("authority")} />
        </label>
        <label className="field">
          Official source link
          <input value={f.source_url} onChange={set("source_url")} placeholder="https://" />
        </label>
      </div>
      <label className="field">
        Description
        <textarea rows={2} value={f.description} onChange={set("description")} />
      </label>
      <label className="field">
        One-line benefit
        <input value={f.benefit_summary} onChange={set("benefit_summary")} />
      </label>

      <h4>Financial terms</h4>
      <div className="grid-3">
        <label className="field">
          Min amount (₹)
          <input type="number" min="0" value={f.min_amount} onChange={set("min_amount")} />
        </label>
        <label className="field">
          Max amount (₹)
          <input type="number" min="0" value={f.max_amount} onChange={set("max_amount")} />
        </label>
        <label className="field">
          Subsidy % (max)
          <input type="number" min="0" max="100" step="0.1" value={f.subsidy_pct} onChange={set("subsidy_pct")} />
        </label>
        <label className="field">
          Interest rate % (blank if set by lender)
          <input type="number" min="0" step="0.1" value={f.interest_rate_pct} onChange={set("interest_rate_pct")} />
        </label>
        <label className="field">
          Ease of process (1 hard – 5 easy)
          <input type="number" min="1" max="5" value={f.ease} onChange={set("ease")} />
        </label>
        <label className="field">
          Loan type
          <input value={f.loan_type} onChange={set("loan_type")} />
        </label>
      </div>
      <label className="field">
        Interest note
        <input value={f.interest_note} onChange={set("interest_note")} />
      </label>
      <label className="field">
        Repayment
        <input value={f.repayment} onChange={set("repayment")} />
      </label>
      <label className="field">
        What the applicant gets
        <input value={f.assistance} onChange={set("assistance")} />
      </label>
      <label className="field">
        Collateral note
        <input value={f.collateral_note} onChange={set("collateral_note")} />
      </label>
      <div className="row wrap">
        <label className="check">
          <input type="checkbox" checked={f.collateral_free} onChange={set("collateral_free")} /> Collateral-free
        </label>
        <label className="check">
          <input type="checkbox" checked={f.indicative} onChange={set("indicative")} /> Show “indicative figures” warning
        </label>
        <label className="check">
          <input type="checkbox" checked={f.is_active} onChange={set("is_active")} /> Active (visible to matching)
        </label>
      </div>

      <h4>Eligibility rules (JSON)</h4>
      <textarea className="code" rows={12} value={f.rulesText} onChange={set("rulesText")} spellCheck={false} />
      <details>
        <summary>Rule format help</summary>
        <div className="help">
          <p>
            Each rule is an object. Fields you can use: <code>category</code>, <code>gender</code>, <code>age</code>,{" "}
            <code>sector</code>, <code>stage</code>, <code>family_income</code>, <code>funding_need</code>. Operators:{" "}
            <code>in</code>, <code>eq</code>, <code>neq</code>, <code>gte</code>, <code>lte</code>, <code>between</code>.
          </p>
          <pre>{`{"field": "category", "op": "in", "value": ["SC","ST"], "label": "SC/ST applicant", "fail_msg": "Only for SC/ST."}
{"field": "funding_need", "op": "between", "value": [100000, 1000000], "label": "Loan ₹1-10 lakh"}
{"any": [ {rule}, {rule} ], "label": "Either condition is enough"}`}</pre>
          <p>
            Allowed values: category = SC, ST, OBC, General, Minority; gender = female, male, other; sector =
            manufacturing, service, trading, artisan, street_vending, agri_allied; stage = new, existing. If the user
            has not told us a value, the app asks them instead of guessing.
          </p>
        </div>
      </details>

      <h4>Documents (one per line)</h4>
      <textarea rows={6} value={f.documentsText} onChange={set("documentsText")} />

      <h4>Where and how to apply</h4>
      <div className="grid-2">
        <label className="field">
          Application channel
          <input value={f.channel} onChange={set("channel")} />
        </label>
        <label className="field">
          Application portal link
          <input value={f.portal_url} onChange={set("portal_url")} placeholder="https://" />
        </label>
      </div>
      <label className="field">
        Steps (one per line)
        <textarea rows={5} value={f.stepsText} onChange={set("stepsText")} />
      </label>

      {error && <div className="alert alert-error">{error}</div>}
      <div className="row">
        <button className="btn btn-primary" disabled={busy}>
          {busy ? "Saving…" : "Save scheme"}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}

export default function Schemes() {
  const [rows, setRows] = useState(null);
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState("");

  const load = () =>
    api("/admin/schemes")
      .then(setRows)
      .catch((e) => setError(e.message));

  useEffect(() => {
    load();
  }, []);

  const act = async (fn) => {
    setError("");
    try {
      await fn();
      await load();
    } catch (e) {
      setError(e.message);
    }
  };

  if (editing) {
    return (
      <div className="stack">
        <h2>Scheme knowledge base</h2>
        <Editor
          initial={editing}
          onCancel={() => setEditing(null)}
          onSaved={() => {
            setEditing(null);
            load();
          }}
        />
      </div>
    );
  }

  return (
    <div className="stack">
      <div className="row between wrap">
        <h2>Scheme knowledge base</h2>
        <button className="btn btn-primary" onClick={() => setEditing({ ...BLANK })}>
          + Add scheme
        </button>
      </div>
      <p className="muted">
        Every scheme record is versioned and carries a last-verified date. The matching engine uses these rules; the AI
        never decides eligibility.
      </p>
      {error && <div className="alert alert-error">{error}</div>}
      {rows === null ? (
        <p className="muted">Loading…</p>
      ) : (
        <div className="card table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>Scheme</th>
                <th>Version</th>
                <th>Verification</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((s) => (
                <tr key={s.id}>
                  <td>
                    <b>{s.name}</b>
                    <br />
                    <small className="muted">
                      {s.code} · {s.authority}
                    </small>
                  </td>
                  <td>v{s.version}</td>
                  <td>
                    <VerifyBadge s={s} />
                  </td>
                  <td>{s.is_active ? <span className="badge badge-green">Active</span> : <span className="badge badge-grey">Hidden</span>}</td>
                  <td className="actions">
                    <button className="btn btn-ghost" onClick={() => setEditing(toForm(s))}>
                      Edit
                    </button>
                    <button
                      className="btn btn-ghost"
                      onClick={() => act(() => api(`/admin/schemes/${s.id}/verify`, { method: "POST" }))}
                      title="Confirm that the data matches the official source today"
                    >
                      Mark verified
                    </button>
                    <button className="btn btn-ghost" onClick={() => act(() => api(`/admin/schemes/${s.id}/active`, { method: "PATCH" }))}>
                      {s.is_active ? "Hide" : "Show"}
                    </button>
                    {s.source_url && (
                      <a className="btn btn-ghost" href={s.source_url} target="_blank" rel="noreferrer">
                        Source ↗
                      </a>
                    )}
                    <button
                      className="btn btn-danger"
                      onClick={() => {
                        if (window.confirm(`Delete "${s.name}" permanently?`)) act(() => api(`/admin/schemes/${s.id}`, { method: "DELETE" }));
                      }}
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
