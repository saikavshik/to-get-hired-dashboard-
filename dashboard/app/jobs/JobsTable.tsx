"use client";

import Link from "next/link";
import { useMemo, useState } from "react";
import { cvApiUrl } from "@/lib/cv-url";

export type JobTableRow = {
  id: number;
  company: string;
  role: string;
  source: string;
  status: string;
  coverage: number | null | undefined;
  hasCv: boolean;
  isFresh: boolean;
  liveStatus?: string;
};

export function JobsTable({
  rows: allRows,
  freshCount,
  total,
}: {
  rows: JobTableRow[];
  freshCount: number;
  total: number;
}) {
  const [freshOnly, setFreshOnly] = useState(false);
  const [sourceFilter, setSourceFilter] = useState<"all" | "career_page" | "portal" | "live_scrape" | "aigtm_0_2_scrape" | "priority_ai_growth_scrape">("all");

  const rows = useMemo(() => {
    return allRows.filter((r) => {
      if (freshOnly && !r.isFresh) return false;
      if (sourceFilter !== "all" && r.source !== sourceFilter) return false;
      return true;
    });
  }, [allRows, freshOnly, sourceFilter]);

  return (
    <>
      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", margin: "12px 0", fontSize: 14 }}>
        <label>
          <input type="checkbox" checked={freshOnly} onChange={(e) => setFreshOnly(e.target.checked)} />{" "}
          Last 7 days only ({freshCount})
        </label>
        <label>
          Source{" "}
          <select value={sourceFilter} onChange={(e) => setSourceFilter(e.target.value as typeof sourceFilter)}>
            <option value="all">All</option>
            <option value="career_page">Career pages</option>
            <option value="portal">Portal</option>
            <option value="live_scrape">Live scrape</option>
            <option value="aigtm_0_2_scrape">AIGTM 0-2</option>
            <option value="priority_ai_growth_scrape">Priority AI growth</option>
          </select>
        </label>
      </div>
      <p style={{ color: "#64748b", fontSize: 13 }}>
        Showing {rows.length} of {total} · Profile: AI GTM & Product Growth Operator v2
      </p>
      <table style={{ width: "100%", borderCollapse: "collapse", marginTop: 8, fontSize: 14 }}>
        <thead>
          <tr style={{ textAlign: "left", borderBottom: "2px solid #e2e8f0" }}>
            <th>ID</th>
            <th>Company</th>
            <th>Role</th>
            <th>Source</th>
            <th>Fresh</th>
            <th>Live</th>
            <th>Status</th>
            <th>Coverage</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id} style={{ borderBottom: "1px solid #f1f5f9" }}>
              <td>{r.id}</td>
              <td>{r.company}</td>
              <td>{r.role.slice(0, 48)}</td>
              <td>{r.source}</td>
              <td>{r.isFresh ? "7d" : "—"}</td>
              <td>{r.liveStatus || "unknown"}</td>
              <td>{r.status}</td>
              <td>{r.coverage != null ? (r.coverage * 100).toFixed(0) + "%" : "—"}</td>
              <td style={{ whiteSpace: "nowrap" }}>
                <Link href={`/jobs/${r.id}`}>View</Link>
                {r.hasCv && (
                  <>
                    {" · "}
                    <a href={cvApiUrl(r.id)} target="_blank" rel="noopener noreferrer">
                      Tailored CV
                    </a>
                  </>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
