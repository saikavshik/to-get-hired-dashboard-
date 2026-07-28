import { KpiCard } from '../components/KpiCard';
import { LinkCard } from '../components/LinkCard';
import LinkToWindowsGuide from '../components/LinkToWindowsGuide';
import { workspaceUrl } from '../lib/workspaceUrl';

const CHANNELS = [
  { id: 'activity', label: 'Activity Feed', metricKey: 'blockedApplyBot', desc: 'Agents & workflow updates' },
  { id: 'career', label: 'Career Pages', metricKey: 'careerPages', desc: 'Direct company applications' },
  { id: 'portals', label: 'Third-Party Platforms', metricKey: 'portals', desc: 'Naukri, Indeed, Wellfound…' },
  { id: 'linkedin', label: 'LinkedIn DMs', metricKey: 'hrContactsTotal', desc: 'Connection requests & InMail' },
  { id: 'email', label: 'Cold Email', metricKey: 'outreachSent', desc: 'Meet Method outreach' },
  { id: 'refs', label: 'References', metricKey: 'referencesTotal', desc: 'Primary + secondary reference pool' },
  { id: 'learning', label: 'Learning', metricKey: 'certsTotal', desc: 'Certs, CV, skills' },
];

export default function Overview({ data, onNavigate, onRefresh }) {
  const o = data?.overview ?? {};
  const links = data?.links ?? {};
  const recentActivity = (data?.activityFeed ?? []).slice(0, 5);

  return (
    <>
      <div className="panel">
        <h2>Command Center Overview</h2>
        <p className="sub">
          Unified view of every channel. Snapshot: {data?.generatedAt ? new Date(data.generatedAt).toLocaleString() : '—'}
        </p>
        <div className="btn-row">
          <button type="button" className="btn btn-primary" onClick={onRefresh}>↻ Refresh snapshot</button>
          <a className="btn btn-ghost" href="https://mail.google.com/mail/u/0/" target="_blank" rel="noopener noreferrer">Gmail</a>
        </div>
        <div className="kpi-grid">
          <KpiCard value={o.totalApplications ?? 0} label="Total Applications" />
          <KpiCard value={o.careerPages ?? 0} label="Career Pages" />
          <KpiCard value={o.portals ?? 0} label="Portal Apps" />
          <KpiCard value={o.outreachSent ?? 0} label="Emails Sent" />
          <KpiCard value={o.referencesPrimary ?? 0} label="Primary Refs" />
          <KpiCard value={o.blockedApplyBot ?? 0} label="Needs Human" />
        </div>
      </div>

      {recentActivity.length > 0 && (
        <div className="panel">
          <h2>Recent Activity</h2>
          <ul className="activity-list compact">
            {recentActivity.map((e, i) => (
              <li key={i} className="activity-item compact">
                <span className="activity-agent">{e.agent}</span>
                <span className="activity-message">{e.message}</span>
                <time>{new Date(e.at).toLocaleString()}</time>
              </li>
            ))}
          </ul>
          <button type="button" className="btn btn-ghost" onClick={() => onNavigate?.('activity')}>View all activity →</button>
        </div>
      )}

      <div className="panel">
        <LinkToWindowsGuide compact />
      </div>

      <div className="panel">
        <h2>Channel Health</h2>
        <p className="sub">Click a channel to drill down</p>
        <div className="channel-grid">
          {CHANNELS.map((ch) => (
            <button
              key={ch.id}
              type="button"
              className="channel-card"
              onClick={() => onNavigate(ch.id)}
              style={{ textAlign: 'left', cursor: 'pointer' }}
            >
              <h3><span className="status-dot active" />{ch.label}</h3>
              <div className="metric">{o[ch.metricKey] ?? '—'}</div>
              <div className="desc">{ch.desc}</div>
            </button>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Linked Dashboards & Tools</h2>
        <p className="sub">Workspace files hosted at /workspace/ · Cold email app at /cold-email/</p>
        <LinkCard href={links.applicationsIndex || workspaceUrl('applications/APPLICATIONS_INDEX.md')} title="Applications Index" desc="All application packets + db snapshot index" external />
        <LinkCard href={links.nextjsDashboardLocal || 'http://localhost:3000'} title="Next.js Dashboard (local)" desc="Run dashboard/ on localhost:3000 for live job queue" external />
        <LinkCard href={links.coldEmailDashboard || '/cold-email/'} title="Cold Email Dashboard (Meet Method)" desc="Email builder + tracker CRM" external />
        <LinkCard href={links.jobLeadsHtml || workspaceUrl('job-leads-june2026.html')} title="Job Leads June 2026" desc="Interactive job leads canvas" external />
        <LinkCard href={links.applyBot || workspaceUrl('apply-bot/packets/index.html')} title="Apply Bot Packets" desc="Semi-automated application pipeline" external />
        <LinkCard href={links.consolidated || workspaceUrl('consolidated.md')} title="Tech Parks Matrix (consolidated.md)" desc="Sriram Mama referral map" external />
        <LinkCard href={links.learningsDoc || workspaceUrl('Learnings- to get hired/Learning Documentation to Get Hired.md')} title="Learnings Log" desc="What works / what fails for getting hired" external />
        <LinkCard href={links.getHiredOverview || workspaceUrl('docs/GET_HIRED_OVERVIEW.md')} title="GET_HIRED_OVERVIEW" desc="Workspace overview doc" external />
      </div>

      {data?.futureChannels?.length > 0 && (
        <div className="panel">
          <h2>More Channels (Brainstorm)</h2>
          <p className="sub">Future or supplementary approaches</p>
          <div className="grid-2">
            {data.futureChannels.map((fc) => (
              <div key={fc.name} className="card">
                <h3>
                  <span className={`status-dot ${fc.status === 'active' ? 'active' : fc.status === 'planned' ? 'pending' : 'planned'}`} />
                  {fc.name}
                </h3>
                <p>{fc.note}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </>
  );
}
