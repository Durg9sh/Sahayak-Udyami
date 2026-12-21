// Simple horizontal bar chart built from plain divs (no chart library needed).
export default function BarList({ data, empty = "No data yet" }) {
  if (!data || data.length === 0) return <p className="muted">{empty}</p>;
  const max = Math.max(...data.map((d) => d.value), 1);
  return (
    <div className="bars">
      {data.map((d) => (
        <div className="bar-row" key={d.label}>
          <span title={d.label}>{d.label}</span>
          <div className="bar">
            <i style={{ width: `${(d.value / max) * 100}%` }} />
          </div>
          <b>{d.value}</b>
        </div>
      ))}
    </div>
  );
}

// Vertical column chart for time series.
export function Columns({ data }) {
  const max = Math.max(...data.map((d) => d.value), 1);
  return (
    <div className="columns" role="img" aria-label="Searches per day">
      {data.map((d) => (
        <div className="col" key={d.label} title={`${d.label}: ${d.value}`}>
          <b>{d.value || ""}</b>
          <i style={{ height: `${(d.value / max) * 100}%` }} />
          <span>{d.label.slice(0, 6)}</span>
        </div>
      ))}
    </div>
  );
}
