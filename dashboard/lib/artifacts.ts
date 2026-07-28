import fs from "fs";
import path from "path";

/** Parent folder of the dashboard (`To Get Hired`). */
export const PROJECT_ROOT = path.resolve(process.cwd(), "..");

/** Resolve artifact path only if it stays inside the project root. */
export function resolveArtifactPath(localPath: string): string | null {
  if (!localPath?.trim()) return null;
  const normalized = path.normalize(localPath.trim());
  const resolved = path.isAbsolute(normalized)
    ? normalized
    : path.join(PROJECT_ROOT, normalized);
  const relative = path.relative(PROJECT_ROOT, resolved);
  if (relative.startsWith("..") || path.isAbsolute(relative)) return null;
  return resolved;
}

export function readArtifactFile(localPath: string): Buffer | null {
  const resolved = resolveArtifactPath(localPath);
  if (!resolved || !fs.existsSync(resolved)) return null;
  return fs.readFileSync(resolved);
}

export function cvApiUrl(jobId: number): string {
  return `/api/artifacts/cv/${jobId}`;
}
