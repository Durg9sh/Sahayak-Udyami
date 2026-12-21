import { useEffect, useState } from "react";
import { api, fmtDate } from "../../api.js";

export default function Activity() {
  const [tab, setTab] = useState("searches");
  const [searches, setSearches] = useState(null);
  const [audit, setAudit] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/admin/searches?limit=100")
      .then(setSearches)
      .catch((e) => setError(e.message));
    api("/admin/audit?limit=100")
      .then(setAudit)
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div className="stack">
      <h2>Activity &amp; audit</h2>
      {error && <div className="alert alert-error">{error}</div>}
      <div className="tabs">
        <button className={tab === "searches" ? "tab active" : "tab"} onClick={() => setTab("searches")}>
          User searches
        </button>
        <button className={tab === "audit" ? "tab active" : "tab"} onClick={() => setTab("audit")}>
          Admin audit log
        </button>
      </div>

      {tab === "searches" && (
        <div className="card table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>When</th>
                <th>User</th>
                <th>What they wrote</th>
                <th>Result</th>
                <th>Top scheme</th>
              </tr>
            </thead>
            <tbody>
              {(searches || []).map((r) => (
                <tr key={r.id}>
                  <td>{fmtDate(r.created_at)}</td>
                  <td>{r.user_email}</td>
                  <td className="wide">{r.query_text || "(answers only)"}</td>
                  <td>
                    <span className="badge badge-green">{r.n_eligible}</span>{" "}
                    <span className="badge badge-amber">{r.n_needs_info}</span>{" "}
                    <span className="badge badge-grey">{r.n_not_eligible}</span>
                  </td>
                  <td>{r.top_scheme_name || "-"}</td>
                </tr>
              ))}
              {searches && searches.length === 0 && (
                <tr>
                  <td colSpan={5} className="muted">
                    No searches yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
          <p className="hint">Result badges: matched / need more info / not a match.</p>
        </div>
      )}

      {tab === "audit" && (
        <div className="card table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>When</th>
                <th>Admin</th>
                <th>Action</th>
                <th>Target</th>
                <th>Detail</th>
              </tr>
            </thead>
            <tbody>
              {(audit || []).map((r) => (
                <tr key={r.id}>
                  <td>{fmtDate(r.created_at)}</td>
                  <td>{r.admin_email}</td>
                  <td>
                    <code>{r.action}</code>
                  </td>
                  <td>{r.target}</td>
                  <td>{r.detail}</td>
                </tr>
              ))}
              {audit && audit.length === 0 && (
                <tr>
                  <td colSpan={5} className="muted">
                    No admin changes yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
