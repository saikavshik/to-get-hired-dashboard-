import { KpiCard } from '../components/KpiCard';
import { DataTable } from '../components/DataTable';
import LinkToWindowsGuide from '../components/LinkToWindowsGuide';

function gmailSearchUrl(company) {
  return `https://mail.google.com/mail/u/0/#search/${encodeURIComponent(company ?? '')}`;
}

export default function CareerPages({ data }) {
  const rows = data?.careerPages ?? [];
  const blocked = data?.needsHuman ?? [];

  const columns = [
    { key: 'company', label: 'Company' },
    { key: 'role', label: 'Role' },
    {
      key: 'status',
      label: 'Status',
      render: (r) => <span className="badge badge-none">{r.status}</span>,
    },
    {
      key: 'actions',
      label: 'Actions',
      render: (r) => (
        <div className="action-cell">
          {r.url && (
            <a className="btn btn-ghost btn-sm" href={r.url} target="_blank" rel="noopener noreferrer">Apply</a>
          )}
          <a className="btn btn-ghost btn-sm" href={gmailSearchUrl(r.company)} target="_blank" rel="noopener noreferrer">Gmail</a>
        </div>
      ),
    },
    {
      key: 'path',
      label: 'Packet',
      render: (r) => <code className="code-sm">{r.path?.split('/').pop()}</code>,
    },
  ];

  return (
    <>
      <div className="panel">
        <h2>Career Page Applications</h2>
        <p className="sub">Direct company applications — open apply URL or search Gmail for follow-ups.</p>
        <div className="kpi-grid">
          <KpiCard value={rows.length} label="Total Packets" />
          <KpiCard value={rows.filter((r) => r.isTopPick).length} label="Top Picks" />
          <KpiCard value={blocked.length} label="Needs Human" />
        </div>
      </div>

      <div className="panel">
        <h2>All Career Page Packets</h2>
        <DataTable columns={columns} rows={rows} searchKey="company" searchPlaceholder="Search company or role…" />
      </div>

      {blocked.length > 0 && (
        <div className="panel">
          <h2>Blocked / Needs Human ({blocked.length})</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Role</th>
                  <th>Blocker</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {blocked.map((j) => (
                  <tr key={j.jobId}>
                    <td>{j.company}</td>
                    <td>{j.role}</td>
                    <td>{j.blocker}</td>
                    <td className="action-cell">
                      {j.url && <a className="btn btn-ghost btn-sm" href={j.url} target="_blank" rel="noopener noreferrer">Open job</a>}
                      <a className="btn btn-ghost btn-sm" href={gmailSearchUrl(j.company)} target="_blank" rel="noopener noreferrer">Gmail</a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="panel">
        <LinkToWindowsGuide compact />
      </div>
    </>
  );
}
