export default function MetricCard({ label, value, tone = "neutral" }) {
  const cardClass =
    tone === "edge"
      ? "metric-card highlight-edge"
      : tone === "cloud"
      ? "metric-card highlight-cloud"
      : "metric-card";

  const valueClass =
    tone === "edge"
      ? "metric-value mono accent-edge"
      : tone === "cloud"
      ? "metric-value mono accent-cloud"
      : "metric-value mono";

  return (
    <div className={cardClass}>
      <span className="metric-label">{label}</span>
      <strong className={valueClass}>{value}</strong>
    </div>
  );
}