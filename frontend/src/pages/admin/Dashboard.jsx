import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../../api.js";
import BarList, { Columns } from "../../components/BarList.jsx";

function Stat({ label, value, tone, to }) {
  const body = (
    <div className={`stat ${tone || ""}`}>
      <strong>{value}</strong>
      <span>{label}</span>
    </div>
  );
  return to ? <Link to={to}>{body}</Link> : body;
}

export default function Dashboard() {
  const [s, setS] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/admin/stats")
      .then(setS)
      .catch((e) => setError(e.message));
  }, []);

  if (error) return <div className="alert alert-error">{error}</div>;
  if (!s) return <p className="muted">Loading dashboard…</p>;

  const needsAttention = s.verification.unverified + s.verification.stale;

  return (
    <div className="stack">
      <h2>Dashboard</h2>

      <div className="stats">
        <Stat label="Registered users" value={s.totals.users} to="/admin/users" />
        <Stat label="Searches run" value={s.totals.searches} to="/admin/activity" />
        <Stat label="Active schemes" value={`${s.totals.active_schemes} / ${s.totals.schemes}`} to="/admin/schemes" />
        <Stat label="Searches with no match" value={s.totals.no_match_searches} tone={s.totals.no_match_searches ? "warn" : ""} />
        <Stat label="Schemes needing verification" value={needsAttention} tone={needsAttention ? "warn" : "ok"} to="/admin/schemes" />
      </div>

      {needsAttention > 0 && (
        <div className="alert alert-info">
          {s.verification.unverified} scheme record(s) have never been verified and {s.verification.stale} are past the
          re-verification window. Compare each with its official source, then click “Mark verified” in the{" "}
          <Link to="/admin/schemes">scheme knowledge base</Link>.
        </div>
      )}

      <section className="card">
        <h3>Searches in the last 14 days</h3>
        <Columns data={s.searches_per_day} />
      </section>

      <div className="grid-2">
        <section className="card">
          <h3>Most recommended schemes</h3>
          <BarList data={s.top_schemes} empty="No recommendations yet" />
        </section>
        <section className="card">
          <h3>Verification status</h3>
          <BarList
            data={[
              { label: "Verified", value: s.verification.verified },
              { label: "Stale", value: s.verification.stale },
              { label: "Unverified", value: s.verification.unverified },
            ]}
          />
        </section>
        <section className="card">
          <h3>Who is searching (category)</h3>
          <BarList data={s.by_category} />
        </section>
        <section className="card">
          <h3>Business types</h3>
          <BarList data={s.by_sector} />
        </section>
      </div>
    </div>
  );
}
