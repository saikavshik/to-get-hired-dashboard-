import Link from "next/link";
import { loadSnapshot, getCvArtifact } from "@/lib/data";
import { JobsTable } from "./JobsTable";

export const dynamic = "force-dynamic";
export const revalidate = 0;

const RECENCY_DAYS = 7;

function isWithinDays(iso: string | undefined, days: number): boolean {
  if (!iso) return false;
  const t = Date.parse(iso);
  if (Number.isNaN(t)) return false;
  return Date.now() - t <= days * 24 * 60 * 60 * 1000;
}

export default function JobsPage() {
  const snap = loadSnapshot();
  const rows = snap.jobs.map((j) => {
    const app = snap.applications.find((a) => a.job_id === j.id);
    const cv = getCvArtifact(snap, j.id);
    const discoveredAt = j.discovered_at;
    return {
      id: j.id,
      company: j.company,
      role: j.role,
      source: j.source,
      status: app?.status || "ready",
      coverage: app?.cv_coverage,
      hasCv: Boolean(cv),
      isFresh: isWithinDays(discoveredAt, RECENCY_DAYS),
      liveStatus: j.live_status,
    };
  });
  const freshCount = rows.filter((r) => r.isFresh).length;

  return (
    <main style={{ maxWidth: 1100, margin: "0 auto", padding: 24, fontFamily: "system-ui,sans-serif" }}>
      <h1>Jobs ({snap.jobs.length})</h1>
      <p><Link href="/">← Overview</Link></p>
      <JobsTable rows={rows} freshCount={freshCount} total={snap.jobs.length} />
    </main>
  );
}
