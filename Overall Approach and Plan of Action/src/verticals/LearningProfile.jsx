import { KpiCard } from '../components/KpiCard';
import { LinkCard } from '../components/LinkCard';
import { ResourceLinkGrid } from '../components/ResourceLinkGrid';
import { workspaceUrl } from '../lib/workspaceUrl';

const LEARNING_LINKS = [
  { title: 'Google Skillshop', url: 'https://skillshop.exceedlms.com/student/catalog', desc: 'Ads + Analytics certs' },
  { title: 'HubSpot Academy', url: 'https://academy.hubspot.com/', desc: 'Marketing + AI courses' },
  { title: 'Meta Blueprint', url: 'https://www.facebook.com/business/learn', desc: 'Meta marketing certs' },
  { title: 'Microsoft Learn', url: 'https://learn.microsoft.com/', desc: 'Azure AI fundamentals' },
  { title: 'AWS Skill Builder', url: 'https://skillbuilder.aws/', desc: 'GenAI learning plan' },
];

export default function LearningProfile({ data }) {
  const learning = data?.learning ?? {};
  const links = data?.links ?? {};
  const certs = learning.certifications ?? [];
  const atsBuilders = learning.hiringResources?.atsResumeBuilders ?? data?.hiringResources?.atsResumeBuilders ?? [];
  const freeEducation = learning.hiringResources?.freeEducation ?? data?.hiringResources?.freeEducation ?? [];

  return (
    <>
      <div className="panel">
        <h2>Learning & Profile Improvement</h2>
        <div className="kpi-grid">
          <KpiCard value={certs.length} label="Cert Queue" />
          <KpiCard value={certs.filter((c) => c.status === 'in_progress').length} label="In Progress" />
        </div>
      </div>

      <div className="panel">
        <h2>Certification Platforms</h2>
        <div className="grid-2">
          {LEARNING_LINKS.map((l) => (
            <a key={l.url} className="link-card" href={l.url} target="_blank" rel="noopener noreferrer">
              <div><strong>{l.title}</strong><span>{l.desc}</span></div>
              <span>→</span>
            </a>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Certification Queue</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>#</th><th>Certification</th><th>Provider</th><th>Status</th></tr>
            </thead>
            <tbody>
              {certs.map((c) => (
                <tr key={c.order}>
                  <td>{c.order}</td>
                  <td>{c.name}</td>
                  <td>{c.provider}</td>
                  <td>
                    <span className={`badge ${c.status === 'in_progress' ? 'badge-interview' : 'badge-none'}`}>
                      {c.status === 'in_progress' ? 'IN PROGRESS' : 'QUEUED'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <LinkCard href={links.certificationDashboard || workspaceUrl('courses and certifications/Certification_Master_Dashboard.md')} title="Certification Master Dashboard" desc="Full execution plans" external />
      </div>

      <div className="panel">
        <h2>ATS Resume Builders</h2>
        <p className="sub">12 tools for ATS-friendly CVs — URLs verified 27 Jul 2026</p>
        <ResourceLinkGrid items={atsBuilders} />
      </div>

      <div className="panel">
        <h2>Free Online Education</h2>
        <p className="sub">Courses + programming practice (W3Schools, HackerRank)</p>
        <ResourceLinkGrid items={freeEducation} />
      </div>

      <div className="panel">
        <h2>CV Optimization</h2>
        <div className="grid-2">
          {(learning.cvOptimization ?? []).map((item) => (
            <div key={item.item} className="card">
              <h3>{item.item}</h3>
              <p>{item.file}</p>
              <span className={`badge ${item.status === 'done' ? 'badge-active' : 'badge-pending'}`}>{item.status.toUpperCase()}</span>
            </div>
          ))}
        </div>
        <LinkCard href={links.myProfile || workspaceUrl('My_Profile.md')} title="My_Profile.md" desc="Canonical profile" external />
        <LinkCard href={workspaceUrl('ATS_Intelligence_Report.md')} title="ATS Intelligence Report" desc="Optimization guide" external />
      </div>

      <div className="panel">
        <h2>Social & Community</h2>
        <div className="grid-2">
          <div className="card">
            <h3>Instagram</h3>
            <p>{learning.social?.instagram?.note}</p>
            <a href="https://www.instagram.com/" target="_blank" rel="noopener noreferrer" className="btn btn-ghost btn-sm">Open Instagram</a>
          </div>
          <div className="card">
            <h3>Discord</h3>
            <p>{learning.social?.discord?.note}</p>
            <a href="https://discord.com/channels/@me" target="_blank" rel="noopener noreferrer" className="btn btn-ghost btn-sm">Open Discord</a>
          </div>
        </div>
      </div>
    </>
  );
}
