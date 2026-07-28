import Link from "next/link";
import { loadSnapshot } from "@/lib/data";

export default function QueuePage() {
  const snap = loadSnapshot();
  const queue = snap.jobs
    .map((j) => {
      const app = snap.applications.find((a) => a.job_id === j.id);
      return { ...j, status: app?.status || "ready" };
    })
    .filter((j) => j.status === "ready");

  return (
    <main style={{ maxWidth: 900, margin: "0 auto", padding: 24, fontFamily: "system-ui,sans-serif" }}>
      <h1>Apply Queue</h1>
      <p><Link href="/">← Overview</Link></p>
      <p style={{ color: "#64748b" }}>
        Default workflow: <strong>apply packets</strong> — bot finds roles, you apply in your logged-in browser.
      </p>
      <div style={{ background: "#ecfdf5", border: "1px solid #6ee7b7", padding: 16, borderRadius: 8, margin: "16px 0" }}>
        <strong>One company (e.g. HubSpot):</strong>
        <pre style={{ margin: "8px 0", fontSize: 13 }}>python apply-bot\runner.py --job-id 1</pre>
        <strong>All companies (test 5 first):</strong>
        <pre style={{ margin: "8px 0", fontSize: 13 }}>python apply-bot\runner.py --all-dashboard --limit-jobs 5</pre>
      </div>
      <ol style={{ marginTop: 16 }}>
        {queue.slice(0, 30).map((j) => (
          <li key={j.id} style={{ marginBottom: 12 }}>
            <Link href={`/jobs/${j.id}`}>{j.company} — {j.role.slice(0, 50)}</Link>
            <br />
            <code style={{ fontSize: 12 }}>python apply-bot\runner.py --job-id {j.id}</code>
          </li>
        ))}
      </ol>
    </main>
  );
}
