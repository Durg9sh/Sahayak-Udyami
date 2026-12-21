import { useState } from "react";
import { inr } from "../api.js";

function VerifyBadge({ state, date }) {
  if (state === "verified") return <span className="badge badge-green">Verified {date}</span>;
  if (state === "stale") return <span className="badge badge-amber">Needs re-verification (last {date})</span>;
  return <span className="badge badge-grey">Not yet verified</span>;
}

function Fact({ label, children }) {
  return (
    <div className="fact">
      <dt>{label}</dt>
      <dd>{children}</dd>
    </div>
  );
}

export default function SchemeCard({ s, mode }) {
  const [checkedDocs, setCheckedDocs] = useState(() => new Set());
  const [copyState, setCopyState] = useState("idle"); // idle | copied | error
  const f = s.financial || {};
  const apply = s.how_to_apply || {};
  const amount =
    f.max_amount > 0 ? (f.min_amount > 0 ? `${inr(f.min_amount)} to ${inr(f.max_amount)}` : `Up to ${inr(f.max_amount)}`) : "As sanctioned";
  const interest =
    f.interest_rate_pct !== null && f.interest_rate_pct !== undefined ? `About ${f.interest_rate_pct}%` : "Set by lender";

  const copyChecklist = async () => {
    const lines = s.documents.map((d, i) => `${checkedDocs.has(i) ? "[x]" : "[ ]"} ${d}`);
    const text = `${s.name} — documents checklist\n${lines.join("\n")}`;
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }
      setCopyState("copied");
      setTimeout(() => setCopyState("idle"), 2200);
    } catch {
      setCopyState("error");
      setTimeout(() => setCopyState("idle"), 2200);
    }
  };

  return (
    <article className={`card scheme scheme-${mode}`}>
      <header className="scheme-head">
        <div>
          {mode === "eligible" && <span className="rank">#{s.rank}</span>}
          <h3>{s.name}</h3>
          <p className="muted">{s.authority}</p>
        </div>
        {mode !== "not_eligible" && (
          <div className="score" title="Fit score for your priority">
            <strong>{s.score}</strong>
            <span>fit</span>
          </div>
        )}
      </header>

      <p>{s.description}</p>
      <div className="badges">
        <VerifyBadge state={s.verification} date={s.last_verified} />
        <span className="badge badge-grey">Record v{s.version}</span>
      </div>

      {mode === "eligible" && (
        <>
          <h4>Why this fits you</h4>
          <ul className="ticks">
            {s.why_fits.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>

          <h4>Financial details</h4>
          <dl className="facts">
            <Fact label="Funding">{amount}</Fact>
            <Fact label="Subsidy">{f.subsidy_pct ? `Up to ${f.subsidy_pct}%` : "None"}</Fact>
            <Fact label="Interest">
              {interest}
              {f.interest_note && <small>{f.interest_note}</small>}
            </Fact>
            <Fact label="Repayment">{f.repayment || "-"}</Fact>
            <Fact label="Collateral">
              {f.collateral_free ? "Not required" : "May be required"}
              {f.collateral_note && <small>{f.collateral_note}</small>}
            </Fact>
            <Fact label="What you get">{f.assistance || s.benefit_summary}</Fact>
          </dl>

          <details>
            <summary>How the fit score is built</summary>
            <div className="bars">
              {s.breakdown.map((b) => (
                <div key={b.key} className="bar-row">
                  <span>{b.label}</span>
                  <div className="bar">
                    <i style={{ width: `${b.value}%` }} />
                  </div>
                  <b>{b.value}</b>
                </div>
              ))}
            </div>
          </details>

          <details open>
            <summary>
              Documents checklist ({checkedDocs.size}/{s.documents.length} done)
            </summary>
            <ul className="checklist">
              {s.documents.map((d, i) => (
                <li key={d}>
                  <label className={checkedDocs.has(i) ? "doc-done" : ""}>
                    <input
                      type="checkbox"
                      checked={checkedDocs.has(i)}
                      onChange={() => {
                        setCheckedDocs((prev) => {
                          const next = new Set(prev);
                          if (next.has(i)) next.delete(i);
                          else next.add(i);
                          return next;
                        });
                      }}
                    />{" "}
                    {d}
                  </label>
                </li>
              ))}
            </ul>
            <button type="button" className="btn btn-ghost" onClick={copyChecklist}>
              {copyState === "copied" ? "✓ Copied!" : copyState === "error" ? "Could not copy" : "📋 Copy checklist"}
            </button>
          </details>

          <details open>
            <summary>Where and how to apply</summary>
            {apply.channel && (
              <p>
                <b>Channel:</b> {apply.channel}
              </p>
            )}
            <ol className="steps">
              {(apply.steps || []).map((st) => (
                <li key={st}>{st}</li>
              ))}
            </ol>
            <div className="row">
              {apply.portal_url && (
                <a className="btn btn-primary" href={apply.portal_url} target="_blank" rel="noreferrer">
                  Open official application route
                </a>
              )}
              {s.source_url && (
                <a className="btn btn-ghost" href={s.source_url} target="_blank" rel="noreferrer">
                  Official source
                </a>
              )}
            </div>
          </details>
        </>
      )}

      {mode === "needs_info" && (
        <p className="alert alert-info">
          Could fit, but we still need: <b>{s.unknown_fields.map((x) => x.replace("_", " ")).join(", ")}</b>. Answer the
          questions above to confirm.
        </p>
      )}

      {mode === "not_eligible" && (
        <>
          <h4>Why it does not match</h4>
          <ul className="crosses">
            {s.why_not.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        </>
      )}

      {s.warnings.length > 0 && mode !== "not_eligible" && (
        <ul className="warnings">
          {s.warnings.map((w) => (
            <li key={w}>{w}</li>
          ))}
        </ul>
      )}
    </article>
  );
}
