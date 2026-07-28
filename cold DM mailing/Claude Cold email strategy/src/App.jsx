import React, { useState, useEffect, useCallback, useMemo } from 'react';

/* ============================================================
   THE MEET METHOD · COLD EMAIL EDITION
   by Shivam Meet — dashboard implementation
   Design: Midnight purple hero + cream main, Helvetica Neue
   ============================================================ */

const STORAGE_KEY = 'meet-method-tracker-v1';

const EMAIL_SECTIONS = [
  { id: 'subject', label: 'Subject Line', limit: '5–8 words', purpose: 'Get them to open the email' },
  { id: 'hook', label: 'Opening Hook', limit: '15–20 words', purpose: 'Show you did homework about them' },
  { id: 'credentials', label: 'Your Credentials', limit: '40–50 words', purpose: 'Prove you are worth their time' },
  { id: 'value', label: 'Value Proposition', limit: '30–40 words', purpose: 'What you can do for THEM' },
  { id: 'cta', label: 'Call to Action', limit: '15–20 words', purpose: 'Clear, easy-to-say-yes request' },
  { id: 'closing', label: 'Closing', limit: '10–15 words', purpose: 'Name, phone, LinkedIn only' },
];

const SUBJECT_LINES = [
  { type: 'Direct Ask', example: 'Internship Inquiry — DU Economics Student' },
  { type: 'Value Led', example: 'Can help with [X Project] — [Your Name]' },
  { type: 'Referral', example: '[Mutual Connection] recommended I reach out' },
  { type: 'Achievement Led', example: 'CAT 96%ile Student Seeking Consulting Internship' },
];

const PROCESS_STEPS = [
  { n: '01', title: 'Role Identification', desc: 'Pick 2–3 domains that interest you. Stop spraying.' },
  { n: '02', title: 'Company Mapping', desc: 'Build 25–40 targets. Mix reach + realistic.' },
  { n: '03', title: 'Decision Makers', desc: 'Find humans who can hire you — not HR.' },
  { n: '04', title: 'Contact Info', desc: 'Apollo, RocketReach, Lusha. Verify emails.' },
  { n: '05', title: 'Cold Outreach', desc: 'Immediate verified outreach. Response-aware follow-up after 24 hours.' },
];

const STATUSES = ['SENT', 'REPLIED', 'NO RESPONSE', 'FOLLOW UP SENT', 'INTERVIEW', 'REJECTED', 'CONVERTED'];

const DEFAULT_TEMPLATE = `Subject: Internship Inquiry — [Your College] [Your Major] Student

Hi [First Name],

I came across [specific thing about them or company]. Be genuine — this line decides whether they keep reading.

I'm [Name], a [Year] student at [College] studying [Major]. Quick highlights:
• [Achievement 1 with number]
• [Achievement 2 — interned at X / won Y]
• [Relevant skill — SQL, Python, GTM, etc.]

I believe I can add value to [Team/Project] by [specific contribution].

Would you be open to a 10-minute call to discuss potential opportunities?

Best,
[Your Name]
[Phone] · [LinkedIn URL]`;

const EMPTY_LEAD = () => ({
  id: crypto.randomUUID(),
  date: new Date().toISOString().slice(0, 10),
  company: '',
  domain: '',
  contact: '',
  designation: '',
  email: '',
  status: 'SENT',
  followUp: '',
  notes: '',
});

function countWords(text) {
  return text.trim() ? text.trim().split(/\s+/).length : 0;
}

function badgeClass(status) {
  const s = status.toUpperCase();
  if (s === 'REPLIED') return 'badge-replied';
  if (s.includes('FOLLOW')) return 'badge-follow';
  if (s === 'INTERVIEW') return 'badge-interview';
  if (s === 'CONVERTED') return 'badge-converted';
  if (s === 'REJECTED') return 'badge-rejected';
  if (s === 'SENT') return 'badge-sent';
  return 'badge-none';
}

function loadLeads() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch {
    /* ignore */
  }
  return [];
}

export default function App() {
  const [tab, setTab] = useState('overview');
  const [leads, setLeads] = useState(loadLeads);
  const [targets, setTargets] = useState([]);
  const [targetSearch, setTargetSearch] = useState('');
  const [targetFilter, setTargetFilter] = useState('priority');
  const [mailboxAudit, setMailboxAudit] = useState(null);
  const [deliveryOps, setDeliveryOps] = useState(null);
  const [futureBatch, setFutureBatch] = useState([]);
  const [draft, setDraft] = useState(DEFAULT_TEMPLATE);
  const [copied, setCopied] = useState(false);
  const [profile, setProfile] = useState({
    name: 'V. Sai Kavshik',
    college: 'Presidency University',
    major: 'CSE-AIML',
    phone: '+91 78928 48358',
    linkedin: 'linkedin.com/in/v-s-kavshik',
    email: 'vsaikavshik2004@gmail.com',
  });

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(leads));
  }, [leads]);

  useEffect(() => {
    fetch('/contacts.json')
      .then((response) => response.json())
      .then(setTargets)
      .catch(() => setTargets([]));
    fetch('/mailbox_audit.json')
      .then((response) => response.json())
      .then(setMailboxAudit)
      .catch(() => setMailboxAudit(null));
    fetch('/future_batch_manifest.json')
      .then((response) => response.json())
      .then(setFutureBatch)
      .catch(() => setFutureBatch([]));
    fetch('/delivery_ops.json')
      .then((response) => response.json())
      .then(setDeliveryOps)
      .catch(() => setDeliveryOps(null));
  }, []);

  const wordCount = useMemo(() => countWords(draft), [draft]);
  const under150 = wordCount <= 150;

  const stats = useMemo(() => {
    const weekAgo = new Date();
    weekAgo.setDate(weekAgo.getDate() - 7);
    const thisWeek = leads.filter((l) => new Date(l.date) >= weekAgo).length;
    const replied = leads.filter((l) => ['REPLIED', 'INTERVIEW', 'CONVERTED'].includes(l.status)).length;
    const rate = leads.length ? Math.round((replied / leads.length) * 100) : 0;
    const verified = targets.filter((target) => target.source?.startsWith('http')).length;
    const priority = targets.filter((target) => target.match_score >= 60).length;
    const sent = targets.filter((target) => target.outreach_status === 'SENT').length;
    const ready = targets.filter((target) => target.outreach_status === 'READY_FOR_NEXT_WEEK').length;
    return { total: leads.length, thisWeek, replied, rate, targets: targets.length, verified, priority, sent, ready };
  }, [leads, targets]);

  const visibleTargets = useMemo(() => {
    const needle = targetSearch.trim().toLowerCase();
    return targets
      .filter((target) => {
        if (targetFilter === 'verified' && !target.source?.startsWith('http')) return false;
        if (targetFilter === 'priority' && target.match_score < 60) return false;
        if (targetFilter === 'ready' && target.outreach_status !== 'READY_FOR_NEXT_WEEK') return false;
        if (!needle) return true;
        return [target.name, target.company, target.email, target.title]
          .join(' ')
          .toLowerCase()
          .includes(needle);
      })
      .slice(0, 250);
  }, [targets, targetFilter, targetSearch]);

  const copyDraft = useCallback(async () => {
    await navigator.clipboard.writeText(draft);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }, [draft]);

  const personalizeTemplate = useCallback(() => {
    setDraft((t) =>
      t
        .replace(/\[Your Name\]/g, profile.name)
        .replace(/\[Name\]/g, profile.name.split(' ').slice(-1)[0] || profile.name)
        .replace(/\[Your College\]/g, profile.college)
        .replace(/\[College\]/g, profile.college)
        .replace(/\[Your Major\]/g, profile.major)
        .replace(/\[Major\]/g, profile.major)
        .replace(/\[Phone\]/g, profile.phone)
        .replace(/\[LinkedIn URL\]/g, profile.linkedin)
    );
  }, [profile]);

  const addLead = () => setLeads((prev) => [...prev, EMPTY_LEAD()]);
  const updateLead = (id, field, value) =>
    setLeads((prev) => prev.map((l) => (l.id === id ? { ...l, [field]: value } : l)));
  const removeLead = (id) => setLeads((prev) => prev.filter((l) => l.id !== id));

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'builder', label: 'Email Builder' },
    { id: 'tracker', label: 'Tracker CRM' },
    { id: 'targets', label: 'Target Pipeline' },
    { id: 'process', label: '5-Step Process' },
    { id: 'subjects', label: 'Subject Lines' },
  ];

  return (
    <div className="app">
      <header className="hero">
        <div className="hero-inner">
          <div>
            <span className="hero-badge">The Meet Method · Cold Email Edition</span>
            <h1>Volume × Personalization = Results</h1>
            <p className="hero-sub">
              The complete cold outreach operating system — verified immediate sends, under 150 words,
              response-aware follow-ups, and delivery recovery tracked like a CRM.
            </p>
            <div className="stats-row">
              <div className="stat-pill">
                <div className="num">{stats.sent}</div>
                <div className="lbl">Sent this week</div>
              </div>
              <div className="stat-pill">
                <div className="num">{deliveryOps?.followup24h?.eligible ?? 0}</div>
                <div className="lbl">Follow-ups eligible</div>
              </div>
              <div className="stat-pill">
                <div className="num">{stats.rate}%</div>
                <div className="lbl">Response rate</div>
              </div>
              <div className="stat-pill">
                <div className="num">{stats.targets}</div>
                <div className="lbl">Ranked targets</div>
              </div>
            </div>
          </div>
          <div className="author-card">
            <div className="avatar">SM</div>
            <div className="author-meta">
              <strong>Shivam Meet</strong>
              <span>12+ internships · 6+ PPOs · Method author</span>
            </div>
          </div>
        </div>
      </header>

      <nav className="nav">
        <div className="nav-inner">
          {tabs.map((t) => (
            <button
              key={t.id}
              type="button"
              className={`nav-btn${tab === t.id ? ' active' : ''}`}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
        </div>
      </nav>

      <main className="main">
        {tab === 'overview' && (
          <>
            <div className="panel">
              <h2>Golden Rule</h2>
              <p className="sub">Both volume and personalization — neither alone works.</p>
              <div className="alert">Your email MUST stay under 150 words. Brevity is respect.</div>
              <div className="grid-2">
                <div className="card">
                  <h3>Immediate execution</h3>
                  <p>{deliveryOps?.immediate?.attempted ?? 0} attempts · {deliveryOps?.immediate?.delivered_no_bounce ?? 0} delivered without a known bounce · {deliveryOps?.immediate?.bounced ?? 0} bounced.</p>
                </div>
                <div className="card">
                  <h3>Follow-up rule</h3>
                  <p>Wait at least 24 hours after successful delivery. Suppress every bounce, reply, opt-out, duplicate incident, and prior follow-up. Use a new company-specific factual hook—never a random nudge.</p>
                </div>
                <div className="card">
                  <h3>Delivery recovery</h3>
                  <p>{deliveryOps?.recovery?.authenticated_alternatives_shortlisted ?? 0} authenticated alternatives · {deliveryOps?.recovery?.recovery_status_counts?.READY ?? 0} failed contacts now have five confirmed same-company routes.</p>
                </div>
                <div className="card">
                  <h3>Latest mailbox audit</h3>
                  <p>
                    {mailboxAudit
                      ? `${mailboxAudit.result.confirmed_bounces} bounces · ${mailboxAudit.result.confirmed_replies} replies · ${mailboxAudit.result.confirmed_interviews} interviews`
                      : 'Mailbox audit data is loading.'}
                  </p>
                  {mailboxAudit && <p className="audit-time">Checked {new Date(mailboxAudit.audited_at).toLocaleString()}</p>}
                </div>
                <div className="card">
                  <h3>CV and send safety</h3>
                  <p>Every eligible message routes the printable CV and must pass delivery, reply, opt-out, duplicate, and truthful-hook checks before send.</p>
                  <p className="audit-time">No date-based batching or premature follow-up.</p>
                </div>
                <div className="card">
                  <h3>Your profile (quick fill)</h3>
                  <div style={{ display: 'grid', gap: '0.5rem', marginTop: '0.5rem' }}>
                    {Object.entries(profile).map(([k, v]) => (
                      <input
                        key={k}
                        placeholder={k}
                        value={v}
                        onChange={(e) => setProfile((p) => ({ ...p, [k]: e.target.value }))}
                      />
                    ))}
                  </div>
                </div>
                <div className="card">
                  <h3>6-part structure</h3>
                  <ul style={{ paddingLeft: '1.1rem', marginTop: '0.35rem' }}>
                    {EMAIL_SECTIONS.map((s) => (
                      <li key={s.id} style={{ marginBottom: '0.35rem' }}>
                        <strong>{s.label}</strong> ({s.limit}) — {s.purpose}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </>
        )}

        {tab === 'builder' && (
          <div className="panel">
            <h2>Cold Email Builder</h2>
            <p className="sub">Edit the template, auto-fill your profile, copy to Gmail/Outlook.</p>
            <textarea value={draft} onChange={(e) => setDraft(e.target.value)} spellCheck />
            <div className="word-meter">
              <span className={under150 ? 'count ok' : 'count over'}>
                {wordCount} / 150 words {under150 ? '✓' : '— trim it down'}
              </span>
              <div className="btn-row" style={{ marginTop: 0 }}>
                <button type="button" className="btn btn-ghost" onClick={personalizeTemplate}>
                  Insert my profile
                </button>
                <button type="button" className="btn btn-primary" onClick={copyDraft}>
                  {copied ? 'Copied!' : 'Copy email'}
                </button>
                <button type="button" className="btn btn-ghost" onClick={() => setDraft(DEFAULT_TEMPLATE)}>
                  Reset template
                </button>
              </div>
            </div>
          </div>
        )}

        {tab === 'tracker' && (
          <div className="panel">
            <h2>Personal CRM Tracker</h2>
            <p className="sub">Every send logged. Saved automatically in your browser.</p>
            <div className="btn-row">
              <button type="button" className="btn btn-primary" onClick={addLead}>
                + Add lead
              </button>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-tertiary)', alignSelf: 'center' }}>
                {leads.length} leads · {stats.thisWeek}/50 this week
              </span>
            </div>
            <div style={{ overflowX: 'auto', marginTop: '1rem' }}>
              <table>
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Company</th>
                    <th>Domain</th>
                    <th>Contact</th>
                    <th>Email</th>
                    <th>Status</th>
                    <th>Follow-up</th>
                    <th>Notes</th>
                    <th />
                  </tr>
                </thead>
                <tbody>
                  {leads.length === 0 && (
                    <tr>
                      <td colSpan={9} style={{ textAlign: 'center', color: 'var(--text-tertiary)', padding: '2rem' }}>
                        No leads yet — add your first outreach row.
                      </td>
                    </tr>
                  )}
                  {leads.map((lead) => (
                    <tr key={lead.id}>
                      <td>
                        <input
                          type="date"
                          value={lead.date}
                          onChange={(e) => updateLead(lead.id, 'date', e.target.value)}
                        />
                      </td>
                      <td>
                        <input value={lead.company} onChange={(e) => updateLead(lead.id, 'company', e.target.value)} />
                      </td>
                      <td>
                        <input value={lead.domain} onChange={(e) => updateLead(lead.id, 'domain', e.target.value)} />
                      </td>
                      <td>
                        <input value={lead.contact} onChange={(e) => updateLead(lead.id, 'contact', e.target.value)} />
                      </td>
                      <td>
                        <input value={lead.email} onChange={(e) => updateLead(lead.id, 'email', e.target.value)} />
                      </td>
                      <td>
                        <select value={lead.status} onChange={(e) => updateLead(lead.id, 'status', e.target.value)}>
                          {STATUSES.map((s) => (
                            <option key={s} value={s}>
                              {s}
                            </option>
                          ))}
                        </select>
                        <div style={{ marginTop: '0.25rem' }}>
                          <span className={`badge ${badgeClass(lead.status)}`}>{lead.status}</span>
                        </div>
                      </td>
                      <td>
                        <input
                          type="date"
                          value={lead.followUp}
                          onChange={(e) => updateLead(lead.id, 'followUp', e.target.value)}
                        />
                      </td>
                      <td>
                        <input value={lead.notes} onChange={(e) => updateLead(lead.id, 'notes', e.target.value)} />
                      </td>
                      <td>
                        <button type="button" className="btn btn-ghost" onClick={() => removeLead(lead.id)}>
                          ✕
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === 'targets' && (
          <div className="panel">
            <h2>Ranked Target Pipeline</h2>
            <p className="sub">
              Central queue generated from the contact PDF, profile fit, and current official careers channels.
              Showing up to 250 matching rows.
            </p>
            <div className="target-controls">
              <input
                placeholder="Search company, contact, email, or title"
                value={targetSearch}
                onChange={(event) => setTargetSearch(event.target.value)}
              />
              <select value={targetFilter} onChange={(event) => setTargetFilter(event.target.value)}>
                <option value="priority">Priority matches</option>
                <option value="verified">Officially verified additions</option>
                <option value="ready">Ready for next week</option>
                <option value="all">All targets</option>
              </select>
            </div>
            <div className="pipeline-summary">
              <span>{targets.length} total targets</span>
              <span>{stats.priority} priority</span>
              <span>{stats.verified} official-source additions</span>
              <span>{stats.sent} sent</span>
              <span>{stats.ready} ready next</span>
              <span>{visibleTargets.length} shown</span>
            </div>
            <div style={{ overflowX: 'auto', marginTop: '1rem' }}>
              <table>
                <thead>
                  <tr>
                    <th>Score</th>
                    <th>Company</th>
                    <th>Contact</th>
                    <th>Role</th>
                    <th>Email</th>
                    <th>Why it fits</th>
                    <th>Status</th>
                    <th>Source</th>
                  </tr>
                </thead>
                <tbody>
                  {visibleTargets.map((target) => (
                    <tr key={`${target.sno}-${target.email}`}>
                      <td><span className="score">{target.match_score}</span></td>
                      <td><strong>{target.company}</strong></td>
                      <td>{target.name}</td>
                      <td>{target.title}</td>
                      <td>{target.email}</td>
                      <td className="reason-cell">{target.match_reason}</td>
                      <td><span className={`badge ${badgeClass(target.outreach_status)}`}>{target.outreach_status}</span></td>
                      <td>
                        {target.source?.startsWith('http') ? (
                          <a href={target.source} target="_blank" rel="noreferrer">Official page</a>
                        ) : 'Original PDF'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === 'process' && (
          <div className="panel">
            <h2>5 Steps — Repeat Weekly</h2>
            <p className="sub">Execute in sequence every week. Consistency beats intensity.</p>
            <div className="process-steps">
              {PROCESS_STEPS.map((s) => (
                <div key={s.n} className="step">
                  <div className="step-num">{s.n}</div>
                  <strong>{s.title}</strong>
                  <span>{s.desc}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {tab === 'subjects' && (
          <div className="panel">
            <h2>Subject Lines That Work</h2>
            <p className="sub">5–8 words. Specific beats clever.</p>
            <div className="grid-2">
              {SUBJECT_LINES.map((s) => (
                <div key={s.type} className="card">
                  <h3>{s.type}</h3>
                  <p style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82rem' }}>{s.example}</p>
                  <button
                    type="button"
                    className="btn btn-ghost"
                    style={{ marginTop: '0.5rem' }}
                    onClick={() => navigator.clipboard.writeText(s.example)}
                  >
                    Copy
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>

      <footer className="footer">
        The Meet Method · Cold Email Edition — inspired by{' '}
        <a href="https://shivam-internship-method.vercel.app/" target="_blank" rel="noreferrer">
          Shivam Meet
        </a>
        {' '}· Dashboard for V. Sai Kavshik
      </footer>
    </div>
  );
}
