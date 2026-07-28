import { useCallback, useEffect, useState } from 'react';
import { KpiCard } from '../components/KpiCard';
import { fetchActivityFeed } from '../lib/api';

const VERTICAL_MAP = {
  career_page: 'career',
  career: 'career',
  portals: 'portals',
  linkedin: 'linkedin',
  email: 'email',
  references: 'refs',
  learning: 'learning',
  tech_parks: 'techparks',
  prep: 'prep',
  snapshot: 'overview',
  general: 'overview',
};

function statusClass(status) {
  const s = (status ?? '').toLowerCase();
  if (s === 'running' || s === 'queued') return 'badge-pending';
  if (s === 'error' || s === 'needs_human') return 'badge-rejected';
  if (s === 'completed') return 'badge-active';
  return 'badge-none';
}

export default function Activity({ data, onNavigate }) {
  const snapshotFeed = data?.activityFeed ?? [];
  const [events, setEvents] = useState(snapshotFeed);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(false);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetchActivityFeed();
      if (res?.events?.length) setEvents(res.events);
      else if (snapshotFeed.length) setEvents(snapshotFeed);
    } finally {
      setLoading(false);
    }
  }, [snapshotFeed]);

  useEffect(() => {
    refresh();
    const t = setInterval(refresh, 30000);
    return () => clearInterval(t);
  }, [refresh]);

  const filtered = events.filter((e) => {
    if (filter === 'all') return true;
    return (e.agent ?? '').includes(filter) || (e.vertical ?? e.channel ?? '').includes(filter);
  });

  const agents = [...new Set(events.map((e) => e.agent).filter(Boolean))];

  return (
    <>
      <div className="panel">
        <h2>Activity Feed</h2>
        <p className="sub">Agents, outreach, apply-bot, and snapshot sync — refreshes every 30s</p>
        <div className="kpi-grid">
          <KpiCard value={events.length} label="Events" />
          <KpiCard value={agents.length} label="Agents" />
          <KpiCard value={events.filter((e) => e.status === 'running').length} label="Running" />
          <KpiCard value={events.filter((e) => e.status === 'needs_human').length} label="Needs Human" />
        </div>
        <div className="btn-row">
          <button type="button" className="btn btn-primary" onClick={refresh} disabled={loading}>
            {loading ? 'Refreshing…' : 'Refresh now'}
          </button>
          <select value={filter} onChange={(e) => setFilter(e.target.value)} className="filter-select">
            <option value="all">All sources</option>
            {agents.map((a) => (
              <option key={a} value={a}>{a}</option>
            ))}
            <option value="outreach">outreach</option>
            <option value="apply-bot">apply-bot</option>
            <option value="snapshot">snapshot</option>
          </select>
        </div>
      </div>

      <div className="panel activity-feed">
        {filtered.length === 0 ? (
          <div className="empty-state">No activity yet. Run agents or `npm run log:activity`.</div>
        ) : (
          <ul className="activity-list">
            {filtered.map((e, i) => {
              const tab = VERTICAL_MAP[e.vertical] ?? VERTICAL_MAP[e.channel];
              return (
                <li key={`${e.at}-${i}`} className="activity-item">
                  <div className="activity-meta">
                    <span className="activity-agent">{e.agent ?? 'system'}</span>
                    <span className={`badge ${statusClass(e.status)}`}>{(e.status ?? 'info').toUpperCase()}</span>
                    <span className="activity-channel">{e.channel ?? e.vertical}</span>
                    <time className="activity-time">{new Date(e.at).toLocaleString()}</time>
                  </div>
                  <p className="activity-message">{e.message}</p>
                  {tab && onNavigate && (
                    <button type="button" className="btn btn-ghost btn-sm" onClick={() => onNavigate(tab)}>
                      Open {tab} →
                    </button>
                  )}
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </>
  );
}
