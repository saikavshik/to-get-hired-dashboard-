import Link from "next/link";
import { notFound } from "next/navigation";
import { cvApiUrl } from "@/lib/cv-url";
import { getJobBundle, loadSnapshot } from "@/lib/data";

export default function JobDetailPage({ params }: { params: { id: string } }) {
  const id = parseInt(params.id, 10);
  const snap = loadSnapshot();
  const bundle = getJobBundle(snap, id);
  if (!bundle) notFound();
  const { job, app, answers, artifacts } = bundle;
  const cv = artifacts.find((a) => a.artifact_type === "cv_pdf");

  return (
    <main style={{ maxWidth: 800, margin: "0 auto", padding: 24, fontFamily: "system-ui,sans-serif" }}>
      <p><Link href="/jobs">← Jobs</Link></p>
      <h1>{job.role}</h1>
      <p style={{ color: "#64748b" }}>{job.company} · {job.region}</p>
      <p><strong>Salary:</strong> {job.salary_display}</p>
      <p><strong>Status:</strong> {app?.status || "ready"} · CV coverage {(app?.cv_coverage || 0) * 100}%</p>
      <p><strong>Live check:</strong> {job.live_status || "unknown"} {job.live_checked_at ? `· ${job.live_checked_at}` : ""}</p>
      <p style={{ marginTop: 12 }}>{job.notes}</p>
      <div style={{ display: "flex", gap: 12, margin: "16px 0", flexWrap: "wrap" }}>
        <a href={job.apply_url} target="_blank" rel="noopener noreferrer" style={btnStyle}>Open apply page</a>
        {cv && (
          <a href={cvApiUrl(id)} target="_blank" rel="noopener noreferrer" style={btnStyle}>
            Tailored CV (local)
          </a>
        )}
      </div>
      <h2>Screening answers</h2>
      {answers.length === 0 && <p style={{ color: "#64748b" }}>No screening answers yet.</p>}
      {answers.slice(0, 8).map((a, i) => (
        <div key={i} style={{ marginBottom: 12 }}>
          <strong>{a.question}</strong>
          <p style={{ fontSize: 14, color: "#334155" }}>
            {formatAnswer(a.answer)}
          </p>
        </div>
      ))}
      <p style={{ marginTop: 20, fontSize: 13, color: "#64748b" }}>
        <strong>Apply packet (default):</strong><br />
        <code>python apply-bot\runner.py --job-id {id}</code>
        <br />
        <span style={{ fontSize: 12 }}>Finds all roles, opens a packet page in your browser. Click each apply link using your normal login.</span>
      </p>
    </main>
  );
}

function formatAnswer(answer: string | undefined) {
  if (!answer?.trim()) return "—";
  return answer.length > 300 ? `${answer.slice(0, 300)}…` : answer;
}

const btnStyle = {
  display: "inline-block",
  padding: "8px 14px",
  background: "#0f172a",
  color: "#fff",
  borderRadius: 6,
  textDecoration: "none",
  fontSize: 14,
} as const;
