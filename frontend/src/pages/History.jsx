import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, fmtDate } from "../api.js";

export default function History() {
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");
  const nav = useNavigate();

  useEffect(() => {
    api("/match/history")
      .then(setRows)
      .catch((e) => setError(e.message));
  }, []);

  return (
    <div className="stack">
      <h2>My searches</h2>
      {error && <div className="alert alert-error">{error}</div>}
      {rows === null && !error && (
        <>
          <div className="card" aria-hidden="true">
            <div className="skeleton skel-line" style={{ width: "45%" }} />
            <div className="skeleton skel-line" style={{ width: "80%" }} />
            <div className="skeleton skel-line" style={{ width: "60%" }} />
          </div>
          <div className="card" aria-hidden="true">
            <div className="skeleton skel-line" style={{ width: "35%" }} />
            <div className="skeleton skel-line" style={{ width: "72%" }} />
            <div className="skeleton skel-line" style={{ width: "55%" }} />
          </div>
        </>
      )}
      {rows && rows.length === 0 && <div className="card muted">You have not searched yet.</div>}
      {rows &&
        rows.map((r) => (
          <article className="card" key={r.id}>
            <div className="row between wrap">
              <span className="muted">{fmtDate(r.created_at)}</span>
              <div className="badges">
                <span className="badge badge-green">{r.n_eligible} matched</span>
                <span className="badge badge-amber">{r.n_needs_info} need info</span>
                <span className="badge badge-grey">{r.n_not_eligible} not a match</span>
              </div>
            </div>
            <p className="quote">{r.query_text || "(answers only)"}</p>
            {r.top_scheme_name && (
              <p>
                Best fit then: <b>{r.top_scheme_name}</b>
              </p>
            )}
            <button className="btn btn-ghost" onClick={() => nav("/", { state: { text: r.query_text } })}>
              Run this search again
            </button>
          </article>
        ))}
    </div>
  );
}
