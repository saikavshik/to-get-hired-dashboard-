import { KpiCard } from '../components/KpiCard';
import { LinkCard } from '../components/LinkCard';
import { workspaceUrl } from '../lib/workspaceUrl';

export default function ColdEmail({ data }) {
  const ce = data?.coldEmail ?? {};
  const links = data?.links ?? {};
  const breakdown = ce.statusBreakdown ?? {};
  const immediate = ce.immediate ?? {};
  const recovery = ce.recovery ?? {};
  const followup = ce.followup24h ?? {};
  const routedEmailQueue = ce.routedEmailQueue ?? [];

  return (
    <>
      <div className="panel">
        <h2>Cold Emailing</h2>
        <p className="sub">
          Meet Method cold email strategy — full builder and CRM live in the dedicated dashboard.
        </p>
        <div className="kpi-grid">
          <KpiCard value={ce.sent ?? 0} label="Sent" />
          <KpiCard value={ce.pending ?? 0} label="Pending" />
          <KpiCard value={ce.skipped ?? 0} label="Skipped" />
        </div>
        <div className="btn-row">
          <a className="btn btn-primary" href={ce.dashboardUrl} target="_blank" rel="noopener noreferrer">
            Open Cold Email Dashboard →
          </a>
        </div>
      </div>

      <div className="panel">
        <h2>Verified Email Routing Queue</h2>
        <p className="sub">
          File-backed drafts from outreach-agent/Queue_Email.json. A row counts as sent only after
          authoritative Gmail confirmation.
        </p>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Recipient</th>
                <th>Company</th>
                <th>Status</th>
                <th>Subject</th>
                <th>Words</th>
                <th>Role check</th>
              </tr>
            </thead>
            <tbody>
              {routedEmailQueue.map((lead) => (
                <tr key={lead.id}>
                  <td>
                    <strong>{lead.name}</strong>
                    <div className="sub">{lead.email}</div>
                  </td>
                  <td>{lead.company}</td>
                  <td><span className="badge badge-sent">{lead.status}</span></td>
                  <td>{lead.emailSubject}</td>
                  <td>{lead.emailWordCount}</td>
                  <td>
                    {lead.roleVerification?.url ? (
                      <a href={lead.roleVerification.url} target="_blank" rel="noopener noreferrer">
                        {lead.roleVerification.result}
                      </a>
                    ) : 'Not checked'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel">
        <h2>Immediate Outreach — Live Delivery State</h2>
        <div className="kpi-grid">
          <KpiCard value={immediate.attempted ?? 0} label="Attempted / logged" />
          <KpiCard value={immediate.sentUnbounced ?? 0} label="Sent, no bounce yet" />
          <KpiCard value={immediate.bounced ?? 0} label="Hard bounced" />
          <KpiCard value={immediate.fileUploadThrottled ?? 0} label="Upload-throttled" />
          <KpiCard value={immediate.duplicateExtraMessages ?? 0} label="Duplicate extras" />
        </div>
        <p className="sub">
          New sends are paused while the bounce recovery pool is authenticated.
          Upload-throttled rows are not counted as undeliverable.
        </p>
      </div>

      <div className="panel">
        <h2>Bounce Recovery — Five Alternatives per Failure</h2>
        <div className="kpi-grid">
          <KpiCard value={recovery.uniqueBounces ?? 0} label="Unique failed addresses" />
          <KpiCard value={recovery.companiesAffected ?? 0} label="Companies affected" />
          <KpiCard value={recovery.authenticatedAlternatives ?? 0} label="Authenticated alternatives" />
          <KpiCard value={recovery.alternativesRequired ?? 0} label="Alternatives required" />
          <KpiCard value={recovery.remainingGap ?? 0} label="Authentication gap" />
        </div>
      </div>

      <div className="panel">
        <h2>24-Hour Follow-Up Engine</h2>
        <div className="kpi-grid">
          <KpiCard value={followup.eligible ?? 0} label="Eligible now" />
          <KpiCard value={followup.waiting ?? 0} label="Waiting 24 hours" />
          <KpiCard value={followup.suppressedBounce ?? 0} label="Bounce-suppressed" />
          <KpiCard value={followup.suppressedDuplicate ?? 0} label="Duplicate-suppressed" />
        </div>
        <p className="sub">{followup.rule}</p>
      </div>

      <div className="panel">
        <h2>Outreach Status Breakdown</h2>
        <div className="pipeline-summary">
          {Object.entries(breakdown).map(([k, v]) => (
            <span key={k}>{k}: {v}</span>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Recent Batches</h2>
        <p className="sub">cold DM mailing/outreach_batch_*</p>
        <ul style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', paddingLeft: '1.25rem' }}>
          {(ce.batches ?? []).map((b) => (
            <li key={b}>{b}</li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h2>Top Subject Lines</h2>
        <div className="grid-2">
          {(ce.topSubjects ?? []).map((s) => (
            <div key={s} className="card">
              <p>{s}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Related Files</h2>
        <LinkCard href={links.outreachQueue || workspaceUrl('cold DM mailing/outreach_queue.json')} title="outreach_queue.json" desc="Full outreach queue" external />
        <LinkCard href={links.hrContacts || workspaceUrl('cold DM mailing/HR_Contact_List.enriched.csv')} title="HR_Contact_List.enriched.csv" desc="Enriched HR contacts" external />
        <LinkCard href={workspaceUrl('cold DM mailing/outreach_batch_immediate_2026-07-25/undelivered_and_alternative_recovery.md')} title="Undelivered and recovery report" desc="All hard bounces and authenticated same-company alternatives" external />
        <LinkCard href={workspaceUrl('cold DM mailing/outreach_batch_immediate_2026-07-25/followup_24h_queue.json')} title="24-hour follow-up queue" desc="Response-aware eligibility and suppression state" external />
        <LinkCard href={links.coldEmailDashboard || '/cold-email/'} title="Cold Email Dashboard (live)" desc="Meet Method app" external />
        <LinkCard href={workspaceUrl('cold DM mailing/Claude Cold email strategy/README.md')} title="Cold email app source" desc="Vite app folder in workspace" external />
      </div>
    </>
  );
}
