import { KpiCard } from '../components/KpiCard';
import { LinkCard } from '../components/LinkCard';
import { workspaceUrl } from '../lib/workspaceUrl';

function mapsUrl(query) {
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}`;
}

function mapsDirections(stops) {
  const q = stops.filter(Boolean).join(' to ');
  return `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent(stops[stops.length - 1] ?? 'Bangalore tech park')}&travelmode=driving`;
}

export default function TechParksFieldVisits({ data }) {
  const tp = data?.techParks ?? {};
  const consulting = data?.consulting ?? {};
  const links = data?.links ?? {};
  const fridayRoute = ['Manyata Tech Park', 'Embassy Tech Village', 'RMZ Ecoworld', 'Bagmane Tech Park'];

  return (
    <>
      <div className="panel">
        <h2>Tech Parks & Field Visits</h2>
        <div className="kpi-grid">
          <KpiCard value={tp.companies?.length ?? 0} label="Campuses" />
          <KpiCard value={tp.priorityA ?? 0} label="Priority A" />
        </div>
        <div className="btn-row">
          <a className="btn btn-primary" href={mapsDirections(fridayRoute)} target="_blank" rel="noopener noreferrer">
            Friday route in Google Maps
          </a>
        </div>
      </div>

      <div className="panel">
        <h2>Friday Route Planner</h2>
        <ul className="route-list">
          {fridayRoute.map((stop) => (
            <li key={stop}>
              {stop}
              <a className="btn btn-ghost btn-sm" href={mapsUrl(stop + ' Bangalore')} target="_blank" rel="noopener noreferrer">Maps</a>
            </li>
          ))}
        </ul>
      </div>

      <div className="panel">
        <h2>Campus Matrix</h2>
        <div className="grid-2">
          {(tp.companies ?? []).slice(0, 12).map((c) => (
            <div key={c.name} className="card">
              <h3>{c.name}</h3>
              <p>{c.excerpt?.slice(0, 100)}…</p>
              <a className="btn btn-ghost btn-sm" href={mapsUrl(`${c.name} Bangalore`)} target="_blank" rel="noopener noreferrer">Open in Maps</a>
            </div>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Visit Checklist</h2>
        <ul className="checklist">
          <li>Confirm visitor access with Sriram Mama contact</li>
          <li>Printed CV + LinkedIn QR</li>
          <li>Priority A first (Broadridge, HCL, Mphasis)</li>
          <li>Log visit in Referral Outcomes</li>
          <li>LinkedIn follow-up within 24h</li>
        </ul>
        <LinkCard href={links.consolidated || workspaceUrl('consolidated.md')} title="consolidated.md" desc="Full tech parks matrix" external />
      </div>

      {consulting.companyCount > 0 && (
        <div className="panel">
          <h2>Premium Consulting Outreach</h2>
          <p className="sub">{consulting.companyCount} firms in Lead_Gen_Outreach_July2026.md</p>
          <LinkCard href={links.leadGenOutreach || workspaceUrl('Lead_Gen_Outreach_July2026.md')} title="Lead Gen Outreach" desc="MBB, Big4, tech targets" external />
        </div>
      )}
    </>
  );
}
