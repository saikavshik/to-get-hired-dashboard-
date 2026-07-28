import React, { useState, useEffect, useCallback } from 'react';
import { KpiCard } from '../components/KpiCard';
import { DataTable } from '../components/DataTable';
import { useToast } from '../context/ToastContext';
import { copyToClipboard } from '../lib/clipboard';

const STORAGE_KEY = 'linkedin-dm-tracker-v1';
const DM_STATUSES = ['QUEUED', 'SENT', 'REPLIED', 'INTERVIEW', 'NO RESPONSE'];

function DmBlock({ label, text, limit, onCopy }) {
  if (!text) return null;
  const over = limit && text.length > limit;
  return (
    <div className="dm-block">
      <div className="dm-block-head">
        <strong>{label}</strong>
        <span className="sub">{text.length}{limit ? ` / ${limit}` : ''} chars</span>
        <button type="button" className="btn btn-ghost btn-sm" onClick={() => onCopy(text)}>Copy</button>
      </div>
      <div className={`template-box${over ? ' template-box-warn' : ''}`}>{text}</div>
    </div>
  );
}

export default function LinkedInDMs({ data }) {
  const dm = data?.linkedinDMs ?? {};
  const liveQueue = dm.liveQueue ?? [];
  const telemetry = dm.telemetry ?? {};
  const { showToast } = useToast();
  const [expandedId, setExpandedId] = useState(null);
  const [tracker, setTracker] = useState([]);
  const onCopy = (text) => copyToClipboard(text, showToast);

  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) setTracker(JSON.parse(saved));
    } catch { /* ignore */ }
  }, []);

  const persist = useCallback((rows) => {
    setTracker(rows);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(rows));
  }, []);

  const addRow = () => {
    persist([
      ...tracker,
      {
        id: crypto.randomUUID(),
        name: '',
        company: '',
        status: 'QUEUED',
        notes: '',
        date: new Date().toISOString().slice(0, 10),
      },
    ]);
  };

  const updateRow = (id, field, value) => {
    persist(tracker.map((r) => (r.id === id ? { ...r, [field]: value } : r)));
  };

  const removeRow = (id) => persist(tracker.filter((r) => r.id !== id));

  const hrColumns = [
    { key: 'name', label: 'Contact' },
    { key: 'company', label: 'Company' },
    { key: 'title', label: 'Title' },
    {
      key: 'status',
      label: 'Email Status',
      render: (r) => <span className="badge badge-sent">{r.status}</span>,
    },
    { key: 'matchScore', label: 'Score' },
  ];

  return (
    <>
      <div className="panel">
        <h2>LinkedIn Outreach (DMs)</h2>
        <p className="sub">
          Connection requests + InMail — separate from cold email. Profile:{' '}
          <a href={dm.linkedInProfile} target="_blank" rel="noopener noreferrer">linkedin.com/in/v-s-kavshik</a>
        </p>
        <div className="kpi-grid">
          <KpiCard value={telemetry.total ?? liveQueue.length} label="Routed Profiles" />
          <KpiCard value={telemetry.queued ?? 0} label="Queued" />
          <KpiCard value={telemetry.draftReady ?? 0} label="Profile-Verified Drafts" />
          <KpiCard value={telemetry.sent ?? 0} label="Authoritatively Sent" />
          <KpiCard value={telemetry.followUpEligible ?? 0} label="24h Follow-ups Due" />
          <KpiCard value={telemetry.replied ?? 0} label="Replies" />
          <KpiCard value={telemetry.errors ?? 0} label="Errors" />
          <KpiCard value={telemetry.staleContacts ?? 0} label="Stale Contacts Suppressed" />
        </div>
      </div>

      <div className="panel">
        <h2>Live LinkedIn Queue</h2>
        <p className="sub">
          File-backed state from outreach-agent/Queue_LinkedIn.json. Sends and replies count only after
          authoritative LinkedIn confirmation.
        </p>
        <div className="linkedin-queue">
          {liveQueue.map((lead) => {
            const roleHook =
              lead.liveRole?.title
              || lead.roleVerification?.title
              || lead.openRole
              || 'General early-career AI/GTM outreach';
            const expanded = expandedId === lead.id;
            return (
              <div key={lead.id} className={`linkedin-lead-card${expanded ? ' expanded' : ''}`}>
                <button
                  type="button"
                  className="linkedin-lead-summary"
                  onClick={() => setExpandedId(expanded ? null : lead.id)}
                >
                  <div className="linkedin-lead-main">
                    <a
                      href={lead.profileUrl}
                      target="_blank"
                      rel="noopener noreferrer"
                      onClick={(e) => e.stopPropagation()}
                    >
                      {lead.name}
                    </a>
                    <span className="sub">{lead.company}</span>
                    <span className="badge badge-sent">{lead.status}</span>
                    <strong>{lead.priorityScore ?? 0}</strong>
                  </div>
                  <div className="sub">{lead.title}</div>
                  <div className="sub">{roleHook}</div>
                  <div className="reason-cell connection-preview">{lead.connectionNote}</div>
                </button>
                {expanded && (
                  <div className="linkedin-lead-drafts">
                    <DmBlock label="Connection note" text={lead.connectionNote} limit={200} onCopy={onCopy} />
                    <DmBlock label="Initial DM (after accept)" text={lead.initialDm} limit={400} onCopy={onCopy} />
                    <DmBlock label="Follow-up DM" text={lead.followUpDm} limit={400} onCopy={onCopy} />
                    {(lead.liveRole?.url || lead.roleVerification?.url) && (
                      <div className="sub">
                        <a
                          href={lead.liveRole?.url || lead.roleVerification?.url}
                          target="_blank"
                          rel="noopener noreferrer"
                        >
                          {lead.liveRole?.jobId || lead.roleVerification?.result || 'Careers route'}
                        </a>
                      </div>
                    )}
                    <div className="sub">{lead.priorityReason}</div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      <div className="panel">
        <h2>DM Templates (generic fallback)</h2>
        <p className="sub">Per-contact drafts above are tailored. Use these only for new leads not in the queue.</p>
        <div className="grid-2">
          <div className="card">
            <h3>Connection Note</h3>
            <DmBlock label="" text={dm.templates?.connectionNote} limit={200} onCopy={onCopy} />
          </div>
          <div className="card">
            <h3>Initial DM</h3>
            <DmBlock label="" text={dm.templates?.initialDm} limit={400} onCopy={onCopy} />
          </div>
          <div className="card">
            <h3>Follow-up DM</h3>
            <DmBlock label="" text={dm.templates?.followUpDM} limit={400} onCopy={onCopy} />
          </div>
        </div>
      </div>

      <div className="panel">
        <h2>DM Tracker (localStorage)</h2>
        <p className="sub">Track LinkedIn-specific outreach separately from email</p>
        <div className="btn-row">
          <button type="button" className="btn btn-primary" onClick={addRow}>+ Add DM Lead</button>
        </div>
        {tracker.length > 0 && (
          <div className="table-wrap" style={{ marginTop: '1rem' }}>
            <table>
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Company</th>
                  <th>Status</th>
                  <th>Date</th>
                  <th>Notes</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {tracker.map((r) => (
                  <tr key={r.id}>
                    <td>
                      <input value={r.name} onChange={(e) => updateRow(r.id, 'name', e.target.value)} />
                    </td>
                    <td>
                      <input value={r.company} onChange={(e) => updateRow(r.id, 'company', e.target.value)} />
                    </td>
                    <td>
                      <select value={r.status} onChange={(e) => updateRow(r.id, 'status', e.target.value)}>
                        {DM_STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
                      </select>
                    </td>
                    <td>{r.date}</td>
                    <td>
                      <input value={r.notes} onChange={(e) => updateRow(r.id, 'notes', e.target.value)} />
                    </td>
                    <td>
                      <button type="button" className="btn btn-ghost" onClick={() => removeRow(r.id)}>×</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="panel">
        <h2>HR Contact Pool (sample)</h2>
        <p className="sub">From HR_Contact_List.enriched.csv — use for LinkedIn lookup</p>
        <DataTable
          columns={hrColumns}
          rows={dm.hrContactsSample ?? []}
          searchKey="company"
          searchPlaceholder="Search contacts…"
        />
      </div>
    </>
  );
}
