import { useState } from "react";
import { inr } from "../api.js";

function VerifyBadge({ state, date }) {
  if (state === "verified") return <span className="badge badge-green">Verified{date ? ` · ${date}` : ""}</span>;
  if (state === "stale") return <span className="badge badge-amber">Needs re-verification{date ? ` · ${date}` : ""}</span>;
  return <span className="badge badge-grey">Not yet verified</span>;
}

function Fact({ label, children }) {
  return (
    <div className="financial-fact">
      <dt>{label}</dt>
      <dd>{children}</dd>
    </div>
  );
}

export default function SchemeCard({ s, mode, section }) {
  const [checkedDocs, setCheckedDocs] = useState(() => new Set());
  const [copyState, setCopyState] = useState("idle");
  const f = s.financial || {};
  const apply = s.how_to_apply || {};
  const documents = s.documents || [];
  const amount = f.max_amount > 0
    ? (f.min_amount > 0 ? `${inr(f.min_amount)} to ${inr(f.max_amount)}` : `Up to ${inr(f.max_amount)}`)
    : "Not listed";
  const interest = f.interest_rate_pct !== null && f.interest_rate_pct !== undefined
    ? `About ${f.interest_rate_pct}%`
    : "Not listed";

  const copyChecklist = async () => {
    const lines = documents.map((document, index) => `${checkedDocs.has(index) ? "[x]" : "[ ]"} ${document}`);
    const text = `${s.name} — documents checklist\n${lines.join("\n")}`;
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const textarea = document.createElement("textarea");
        textarea.value = text;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand("copy");
        document.body.removeChild(textarea);
      }
      setCopyState("copied");
      setTimeout(() => setCopyState("idle"), 2200);
    } catch {
      setCopyState("error");
      setTimeout(() => setCopyState("idle"), 2200);
    }
  };

  return (
    <article
      className={`card scheme-panel scheme-panel-${section}`}
      role="tabpanel"
      id={`scheme-panel-${section}`}
      aria-labelledby={`scheme-tab-${section}`}
    >
      {section === "why" && (
        <div className="scheme-panel-content">
          <div className="scheme-record-meta">
            <VerifyBadge state={s.verification} date={s.last_verified} />
            <span className="badge badge-grey">Record v{s.version}</span>
          </div>
          <p className="scheme-description">{s.benefit_summary || s.description}</p>
          {s.benefit_summary && s.description && s.description !== s.benefit_summary && (
            <p className="scheme-description-secondary">{s.description}</p>
          )}
          {mode === "eligible" && (
            <>
              <h2>Why this may fit</h2>
              {s.why_fits.length > 0 ? (
                <ul className="ticks">{s.why_fits.map((reason) => <li key={reason}>{reason}</li>)}</ul>
              ) : (
                <p className="hint">No specific match reasons are listed for this record.</p>
              )}
              {s.breakdown.length > 0 && (
                <details className="score-details">
                  <summary>How the fit score is built</summary>
                  <div className="bars">
                    {s.breakdown.map((item) => (
                      <div key={item.key} className="bar-row">
                        <span>{item.label}</span>
                        <div className="bar"><i style={{ width: `${item.value}%` }} /></div>
                        <b>{item.value}</b>
                      </div>
                    ))}
                  </div>
                </details>
              )}
            </>
          )}
          {mode === "needs_info" && (
            <div className="alert alert-info">
              This could fit, but more information is needed:{" "}
              <b>{s.unknown_fields.map((field) => field.replaceAll("_", " ")).join(", ") || "some eligibility details"}</b>.
            </div>
          )}
          {mode === "not_eligible" && (
            <>
              <h2>Why it doesn’t match</h2>
              {s.why_not.length > 0 ? (
                <ul className="crosses">{s.why_not.map((reason) => <li key={reason}>{reason}</li>)}</ul>
              ) : (
                <p className="hint">This scheme does not match the details entered.</p>
              )}
            </>
          )}
          {s.warnings.length > 0 && (
            <ul className="warnings">{s.warnings.map((warning) => <li key={warning}>{warning}</li>)}</ul>
          )}
        </div>
      )}

      {section === "money" && (
        <div className="scheme-panel-content">
          <div className="scheme-panel-title">
            <span className="eyebrow">FINANCIAL SUPPORT</span>
            <h2>Funding details</h2>
            <p>Only information recorded for this scheme is shown here. Confirm current terms with the official source.</p>
          </div>
          <dl className="financial-grid">
            <Fact label="Funding">{amount}</Fact>
            <Fact label="Subsidy">
              {f.subsidy_pct !== null && f.subsidy_pct !== undefined ? `${f.subsidy_pct}%` : "Not listed"}
            </Fact>
            <Fact label="Interest">
              {interest}
              {f.interest_note && <small>{f.interest_note}</small>}
            </Fact>
            <Fact label="Repayment">{f.repayment || "Not listed"}</Fact>
            <Fact label="Collateral">
              {f.collateral_free === true ? "Not required" : f.collateral_free === false ? "May be required" : "Not specified"}
              {f.collateral_note && <small>{f.collateral_note}</small>}
            </Fact>
            <Fact label="Assistance">{f.assistance || s.benefit_summary || "Not listed"}</Fact>
          </dl>
          <div className="scheme-data-note">
            <span aria-hidden="true">i</span>
            Amounts, rates and terms may change. Check the latest official notification before applying.
          </div>
        </div>
      )}

      {section === "documents" && (
        <div className="scheme-panel-content">
          <div className="scheme-panel-title">
            <span className="eyebrow">BEFORE YOU APPLY</span>
            <h2>Documents checklist</h2>
            <p>Use this to track your preparation; the official scheme source has the final requirements.</p>
          </div>
          {documents.length > 0 ? (
            <>
              <div className="checklist-progress">
                <span>{checkedDocs.size}/{documents.length} ready</span>
                <div className="bar"><i style={{ width: `${(checkedDocs.size / documents.length) * 100}%` }} /></div>
              </div>
              <ul className="checklist document-list">
                {documents.map((item, index) => (
                  <li key={`${item}-${index}`}>
                    <label className={checkedDocs.has(index) ? "doc-done" : ""}>
                      <input
                        type="checkbox"
                        checked={checkedDocs.has(index)}
                        onChange={() => setCheckedDocs((previous) => {
                          const next = new Set(previous);
                          if (next.has(index)) next.delete(index);
                          else next.add(index);
                          return next;
                        })}
                      />
                      <span>{item}</span>
                    </label>
                  </li>
                ))}
              </ul>
              <button type="button" className="btn btn-ghost copy-checklist" onClick={copyChecklist}>
                {copyState === "copied" ? "Copied" : copyState === "error" ? "Could not copy" : "Copy checklist"}
              </button>
            </>
          ) : (
            <div className="scheme-data-note">
              <span aria-hidden="true">i</span>
              A document checklist was not provided in this scheme record. Confirm requirements with the official source.
            </div>
          )}
        </div>
      )}

      {section === "apply" && (
        <div className="scheme-panel-content">
          <div className="scheme-panel-title">
            <span className="eyebrow">APPLICATION</span>
            <h2>How to apply</h2>
            <p>Follow the official instructions; requirements may vary by lender or location.</p>
          </div>
          {apply.channel && <p className="apply-channel"><b>Channel</b><span>{apply.channel}</span></p>}
          {apply.steps?.length > 0 ? (
            <ol className="apply-steps">
              {apply.steps.map((step, index) => <li key={`${step}-${index}`}><span>{index + 1}</span><p>{step}</p></li>)}
            </ol>
          ) : (
            <div className="scheme-data-note">
              <span aria-hidden="true">i</span>
              Application steps are not listed in this record. Check the official source for the current process.
            </div>
          )}
          <div className="apply-links">
            {apply.portal_url && (
              <a className="btn btn-primary" href={apply.portal_url} target="_blank" rel="noreferrer">Open application route</a>
            )}
            {s.source_url && (
              <a className="btn btn-ghost" href={s.source_url} target="_blank" rel="noreferrer">Official source</a>
            )}
          </div>
        </div>
      )}
    </article>
  );
}
