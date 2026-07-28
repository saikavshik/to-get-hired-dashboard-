import { KpiCard } from '../components/KpiCard';
import { DataTable } from '../components/DataTable';
import { ResourceLinkGrid } from '../components/ResourceLinkGrid';

export default function ThirdPartyPlatforms({ data }) {
  const platforms = data?.portals ?? [];
  const apps = data?.portalApplications ?? [];
  const remotePlatforms = data?.hiringResources?.remoteAndJobPlatforms ?? [];

  const appColumns = [
    { key: 'company', label: 'Company' },
    { key: 'role', label: 'Role' },
    {
      key: 'status',
      label: 'Status',
      render: (r) => <span className="badge badge-none">{r.status}</span>,
    },
    { key: 'location', label: 'Location' },
    { key: 'salary', label: 'Salary Band' },
  ];

  return (
    <>
      <div className="panel">
        <h2>Third-Party Job Platforms</h2>
        <p className="sub">
          Wellfound, Naukri, Indeed, Glassdoor, Monster, Instahyre, and {platforms.length} platforms tracked.
        </p>
        <div className="kpi-grid">
          <KpiCard value={platforms.length} label="Platforms" />
          <KpiCard value={apps.length} label="Portal Applications" />
          <KpiCard value={platforms.filter((p) => p.tier === 'P1').length} label="P1 Priority" />
        </div>
      </div>

      <div className="panel">
        <h2>Remote, Freelance & Global Job Boards</h2>
        <p className="sub">
          {remotePlatforms.length} curated boards — URLs verified 27 Jul 2026. LinkedIn short links resolved to final destinations.
        </p>
        <ResourceLinkGrid items={remotePlatforms} />
      </div>

      <div className="panel">
        <h2>Platform Catalog</h2>
        <p className="sub">Profile setup + search templates per portal</p>
        <div className="grid-2">
          {platforms.map((p) => (
            <div key={p.platform} className="card">
              <h3>
                <span className="tier-pill">{p.tier}</span>
                {p.platform}
              </h3>
              <p>
                <a href={p.baseUrl} target="_blank" rel="noopener noreferrer">{p.baseUrl}</a>
              </p>
              {p.note && <p style={{ marginTop: '0.35rem', fontStyle: 'italic' }}>{p.note}</p>}
              <p className="audit-time">{p.applicationCount} applications in workspace</p>
            </div>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Portal Application Packets ({apps.length})</h2>
        <DataTable columns={appColumns} rows={apps} searchKey="company" searchPlaceholder="Search portal applications…" />
      </div>
    </>
  );
}
