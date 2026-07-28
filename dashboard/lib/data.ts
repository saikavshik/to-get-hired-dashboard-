import fs from "fs";
import path from "path";

export type JobRow = {
  id: number;
  role: string;
  company: string;
  location_tier: string;
  region: string;
  job_type: string;
  salary_display: string;
  salary_min_inr: number;
  apply_url: string;
  source: string;
  folder_slug: string;
  notes: string;
  is_top_pick: boolean;
  discovered_at?: string;
  profile_version?: string;
  live_status?: string;
  live_checked_at?: string;
  live_check_reason?: string;
};

export type ApplicationRow = {
  job_id: number;
  status: string;
  cv_coverage: number | null;
  scrape_status: string | null;
};

export type Snapshot = {
  synced_at: string;
  jobs: JobRow[];
  applications: ApplicationRow[];
  screening_answers: { job_id: number; question: string; answer: string }[];
  artifacts: { job_id: number; artifact_type: string; local_path: string }[];
  apply_runs?: { job_id: number; status: string; ran_at?: string; message?: string }[];
};

export function getCvArtifact(snapshot: Snapshot, jobId: number) {
  return snapshot.artifacts.find((a) => a.job_id === jobId && a.artifact_type === "cv_pdf");
}

export function loadSnapshot(): Snapshot {
  const p = path.join(process.cwd(), "..", "applications", "db_snapshot.json");
  const raw = fs.readFileSync(p, "utf-8");
  return JSON.parse(raw) as Snapshot;
}

export function getJobBundle(snapshot: Snapshot, id: number) {
  const job = snapshot.jobs.find((j) => j.id === id);
  if (!job) return null;
  const app = snapshot.applications.find((a) => a.job_id === id);
  const answers = snapshot.screening_answers.filter((a) => a.job_id === id);
  const artifacts = snapshot.artifacts.filter((a) => a.job_id === id);
  return { job, app, answers, artifacts };
}
