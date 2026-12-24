import { inr } from "../api.js";

export default function CompareTable({ items }) {
  if (items.length < 2) return null;
  const rows = [
    ["Funding up to", (f) => (f.max_amount > 0 ? inr(f.max_amount) : "As sanctioned")],
    ["Subsidy", (f) => (f.subsidy_pct ? `Up to ${f.subsidy_pct}%` : "None")],
    ["Interest", (f) => (f.interest_rate_pct != null ? `About ${f.interest_rate_pct}%` : f.interest_note || "Set by lender")],
    ["Repayment", (f) => f.repayment || "-"],
    ["Collateral", (f) => (f.collateral_free === true ? "Not required" : f.collateral_free === false ? "May be required" : "Not specified")],
  ];
  return (
    <section className="card">
      <h3>Compare your options side by side</h3>
      <div className="table-wrap">
        <table className="table compare">
          <thead>
            <tr>
              <th />
              {items.map((s) => (
                <th key={s.code}>
                  #{s.rank} {s.name}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map(([label, fn]) => (
              <tr key={label}>
                <th>{label}</th>
                {items.map((s) => (
                  <td key={s.code}>{fn(s.financial || {})}</td>
                ))}
              </tr>
            ))}
            <tr>
              <th>Fit score</th>
              {items.map((s) => (
                <td key={s.code}>
                  <b>{s.score}</b> / 100
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  );
}
