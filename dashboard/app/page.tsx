import Link from "next/link";
import { loadSnapshot } from "@/lib/data";

export default function HomePage() {
  const snap = loadSnapshot();
  const ready = snap.applications.filter((a) => a.status === "ready").length;
  const applied = snap.applications.filter((a) => a.status === "applied").length;
  const avgCov =
    snap.applications.reduce((s, a) => s + (a.cv_coverage || 0), 0) /
    Math.max(snap.applications.length, 1);

  return (
    <main style={{ maxWidth: 960, margin: "0 auto", padding: 24, fontFamily: "system-ui,sans-serif" }}>
      <h1 style={{ fontSize: 28, fontWeight: 800 }}>To Get Hired — Command Center</h1>
      <p style={{ color: "#64748b" }}>AI GTM & Product Growth Operator v2 · synced {snap.synced_at}</p>
      <nav style={{ display: "flex", gap: 12, margin: "20px 0" }}>
        <Link href="/jobs">Jobs</Link>
        <Link href="/queue">Apply queue</Link>
        <Link href="/activity">Activity</Link>
      </nav>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(140px,1fr))", gap: 12 }}>
        <Stat label="Total jobs" value={String(snap.jobs.length)} />
        <Stat label="Ready to apply" value={String(ready)} />
        <Stat label="Applied" value={String(applied)} />
        <Stat label="Avg CV coverage" value={(avgCov * 100).toFixed(0) + "%"} />
      </div>
      <p style={{ marginTop: 24, fontSize: 14, color: "#475569" }}>
        Backend: reads <code>applications/db_snapshot.json</code> (run <code>python sync/sync_to_supabase.py</code>).
        Set Supabase env vars in <code>.env</code> for cloud sync.
      </p>
    </main>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div style={{ background: "#fff", border: "1px solid #e2e8f0", borderRadius: 8, padding: 16 }}>
      <div style={{ fontSize: 24, fontWeight: 700 }}>{value}</div>
      <div style={{ fontSize: 13, color: "#64748b" }}>{label}</div>
    </div>
  );
}
