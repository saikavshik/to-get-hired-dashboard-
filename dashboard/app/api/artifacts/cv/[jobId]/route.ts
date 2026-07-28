import fs from "fs";
import path from "path";
import { NextResponse } from "next/server";
import { PROJECT_ROOT, readArtifactFile, resolveArtifactPath } from "@/lib/artifacts";
import { getJobBundle, loadSnapshot } from "@/lib/data";

export async function GET(
  _req: Request,
  { params }: { params: { jobId: string } }
) {
  const id = parseInt(params.jobId, 10);
  if (Number.isNaN(id)) {
    return NextResponse.json({ error: "Invalid job id" }, { status: 400 });
  }

  const bundle = getJobBundle(loadSnapshot(), id);
  if (!bundle) {
    return NextResponse.json({ error: "Job not found" }, { status: 404 });
  }

  const cvPath = path.join(PROJECT_ROOT, "Printable Printable Latest VSaiKavshik_ATS_Polished_CV.pdf");
  const cv = { local_path: cvPath };

  const resolved = resolveArtifactPath(cv.local_path);
  if (!resolved) {
    return NextResponse.json({ error: "CV path is not allowed" }, { status: 403 });
  }
  if (!fs.existsSync(resolved)) {
    return NextResponse.json(
      { error: "CV file missing on disk", path: cv.local_path },
      { status: 404 }
    );
  }

  const data = readArtifactFile(cv.local_path);
  if (!data) {
    return NextResponse.json({ error: "Could not read CV file" }, { status: 500 });
  }

  const filename = path.basename(resolved);
  return new NextResponse(new Uint8Array(data), {
    headers: {
      "Content-Type": "application/pdf",
      "Content-Disposition": `inline; filename="${filename}"`,
      "Cache-Control": "no-store",
    },
  });
}
