import Link from "next/link";
import { loadSnapshot } from "@/lib/data";

export default function ActivityPage() {
  const snap = loadSnapshot();
  const runs = snap.apply_runs ?? [];

  return (
    <main style={{ maxWidth: 800, margin: "0 auto", padding: 24, fontFamily: "system-ui,sans-serif" }}>
      <h1>Apply Activity</h1>
      <p><Link href="/">← Overview</Link></p>
      <p style={{ color: "#64748b" }}>
        Apply runs are logged to <code>applications/db_snapshot.json</code> → <code>apply_runs</code>
        when Supabase is connected, or locally via <code>apply-bot/runner.py</code>.
      </p>
      {runs.length === 0 ? (
        <p style={{ marginTop: 16, color: "#64748b" }}>No apply runs recorded yet.</p>
      ) : (
        <ul style={{ marginTop: 16 }}>
          {runs.map((run, i) => (
            <li key={i} style={{ marginBottom: 8 }}>
              Job #{run.job_id} · {run.status}
              {run.ran_at ? ` · ${run.ran_at}` : ""}
              {run.message ? ` — ${run.message}` : ""}
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
