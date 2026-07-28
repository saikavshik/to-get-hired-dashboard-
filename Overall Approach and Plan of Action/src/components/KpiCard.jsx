export function KpiCard({ value, label }) {
  return (
    <div className="kpi-tile">
      <div className="val">{value}</div>
      <div className="label">{label}</div>
    </div>
  );
}
