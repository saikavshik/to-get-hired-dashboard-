import React, { useState, useEffect, useCallback } from 'react';
import { ToastProvider } from './context/ToastContext';
import Overview from './verticals/Overview';
import Activity from './verticals/Activity';
import CareerPages from './verticals/CareerPages';
import ThirdPartyPlatforms from './verticals/ThirdPartyPlatforms';
import LinkedInDMs from './verticals/LinkedInDMs';
import ColdEmail from './verticals/ColdEmail';
import References from './verticals/References';
import LearningProfile from './verticals/LearningProfile';
import InterviewPrep from './verticals/InterviewPrep';
import TechParksFieldVisits from './verticals/TechParksFieldVisits';

const TABS = [
  { id: 'overview', label: 'Overview', icon: '◉' },
  { id: 'activity', label: 'Activity', icon: '◎' },
  { id: 'career', label: 'Career', icon: '▣' },
  { id: 'portals', label: 'Portals', icon: '▤' },
  { id: 'linkedin', label: 'LinkedIn', icon: 'in' },
  { id: 'email', label: 'Email', icon: '✉' },
  { id: 'refs', label: 'Refs', icon: '★' },
  { id: 'learning', label: 'Learn', icon: '◈' },
  { id: 'prep', label: 'Prep', icon: '?' },
  { id: 'techparks', label: 'Parks', icon: '⌖' },
];

const TAB_MAP = {
  overview: Overview,
  activity: Activity,
  career: CareerPages,
  portals: ThirdPartyPlatforms,
  linkedin: LinkedInDMs,
  email: ColdEmail,
  refs: References,
  learning: LearningProfile,
  prep: InterviewPrep,
  techparks: TechParksFieldVisits,
};

function AppShell() {
  const [tab, setTab] = useState('overview');
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadSnapshot = useCallback(async () => {
    setLoading(true);
    try {
      const r = await fetch(`/workspace-snapshot.json?t=${Date.now()}`);
      if (!r.ok) throw new Error('Snapshot not found — run npm run snapshot');
      setData(await r.json());
      setError(null);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSnapshot();
  }, [loadSnapshot]);

  const ActivePanel = TAB_MAP[tab] ?? Overview;
  const o = data?.overview ?? {};

  return (
    <div className="app">
      <header className="hero">
        <div className="hero-inner">
          <div>
            <div className="hero-badge">To Get Hired · Command Center</div>
            <h1>Overall Approach & Plan of Action</h1>
            <p className="hero-sub">
              Every channel to schedule HR interviews — live on PC and phone (install PWA).
            </p>
          </div>
          <div className="author-card">
            <div className="avatar">SK</div>
            <div className="author-meta">
              <strong>V. Sai Kavshik</strong>
              <span>AI GTM & Product Growth Operator · Bangalore</span>
            </div>
          </div>
          {data && (
            <div className="stats-row">
              <div className="stat-pill">
                <div className="num">{o.totalApplications ?? 0}</div>
                <div className="lbl">Applications</div>
              </div>
              <div className="stat-pill">
                <div className="num">{o.outreachSent ?? 0}</div>
                <div className="lbl">Emails Sent</div>
              </div>
              <div className="stat-pill">
                <div className="num">{o.referencesPrimary ?? 0}</div>
                <div className="lbl">Primary Refs</div>
              </div>
              <div className="stat-pill">
                <div className="num">{o.blockedApplyBot ?? 0}</div>
                <div className="lbl">Needs Human</div>
              </div>
            </div>
          )}
        </div>
      </header>

      <nav className="nav desktop-nav">
        <div className="nav-inner">
          {TABS.map((t) => (
            <button
              key={t.id}
              type="button"
              className={`nav-btn${tab === t.id ? ' active' : ''}`}
              onClick={() => setTab(t.id)}
            >
              {t.label}
            </button>
          ))}
          <button type="button" className="nav-btn refresh-btn" onClick={loadSnapshot} title="Refresh snapshot">
            ↻
          </button>
        </div>
      </nav>

      <nav className="mobile-bottom-nav" aria-label="Mobile navigation">
        {TABS.slice(0, 5).map((t) => (
          <button
            key={t.id}
            type="button"
            className={`mobile-nav-btn${tab === t.id ? ' active' : ''}`}
            onClick={() => setTab(t.id)}
          >
            <span className="mobile-nav-icon">{t.icon}</span>
            <span className="mobile-nav-label">{t.label}</span>
          </button>
        ))}
        <button type="button" className="mobile-nav-btn" onClick={() => setTab('refs')}>
          <span className="mobile-nav-icon">★</span>
          <span className="mobile-nav-label">Refs</span>
        </button>
      </nav>

      <main className="main">
        {error && (
          <div className="alert">
            {error}. Run <code>npm run snapshot</code>, then refresh.
          </div>
        )}
        {loading && !data && !error && <div className="skeleton-panel">Loading workspace snapshot…</div>}
        {data && <ActivePanel data={data} onNavigate={setTab} onRefresh={loadSnapshot} />}
      </main>

      <footer className="footer">
        Snapshot: {data?.generatedAt ? new Date(data.generatedAt).toLocaleString() : '—'}
        {' · '}
        <button type="button" className="linkish" onClick={loadSnapshot}>Reload data</button>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <ToastProvider>
      <AppShell />
    </ToastProvider>
  );
}
