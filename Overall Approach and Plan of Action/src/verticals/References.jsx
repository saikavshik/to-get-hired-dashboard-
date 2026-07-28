import { useCallback, useMemo, useState } from 'react';
import { KpiCard } from '../components/KpiCard';
import QuickReferenceForm from '../components/QuickReferenceForm';
import LinkToWindowsGuide from '../components/LinkToWindowsGuide';
import EditableReferenceTable from '../components/EditableReferenceTable';
import {
  mergeContacts,
  readLocalNewContacts,
  readLocalOverrides,
  readTierOverrides,
  writeLocalNewContacts,
  writeLocalOverrides,
  writeTierOverrides,
} from '../lib/api';

function contactHaystack(contact) {
  return [
    contact.name,
    contact.relationship,
    contact.organization,
    contact.title,
    contact.notes,
    contact.context,
    contact.valueToUs,
    contact.lastTalk,
    contact.classificationReason,
    ...(contact.phones ?? []),
    ...(contact.emails ?? []),
  ].filter(Boolean).join(' ').toLowerCase();
}

export default function References({ data }) {
  const refs = data?.references ?? {};
  const [tierOverrides, setTierOverrides] = useState(readTierOverrides);
  const [overrides, setOverrides] = useState(readLocalOverrides);
  const [newContacts, setNewContacts] = useState(readLocalNewContacts);
  const [search, setSearch] = useState('');
  const [importText, setImportText] = useState('');
  const [outcomes, setOutcomes] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('referral-outcomes-v1') ?? '[]');
    } catch {
      return [];
    }
  });

  const contacts = useMemo(
    () => mergeContacts(refs.contacts, overrides, newContacts, tierOverrides),
    [refs.contacts, overrides, newContacts, tierOverrides],
  );

  const normalizedSearch = search.trim().toLowerCase();
  const filtered = useMemo(
    () => contacts.filter((c) => !normalizedSearch || contactHaystack(c).includes(normalizedSearch)),
    [contacts, normalizedSearch],
  );
  const primary = contacts.filter((c) => c.tier === 'primary');
  const secondary = contacts.filter((c) => c.tier === 'secondary');
  const primaryVisible = filtered.filter((c) => c.tier === 'primary');
  const secondaryVisible = filtered.filter((c) => c.tier === 'secondary');

  const moveContact = (id, tier) => {
    const next = { ...tierOverrides, [id]: tier };
    setTierOverrides(next);
    writeTierOverrides(next);
    const o = { ...overrides, [id]: { ...(overrides[id] ?? {}), tier } };
    setOverrides(o);
    writeLocalOverrides(o);
  };

  const handleFieldPatch = (id, patch) => {
    const o = { ...overrides, [id]: { ...(overrides[id] ?? {}), ...patch } };
    setOverrides(o);
    writeLocalOverrides(o);
  };

  const handleQuickAdd = useCallback((contact) => {
    setNewContacts((prev) => {
      const next = [...prev, contact];
      writeLocalNewContacts(next);
      return next;
    });
  }, []);

  const resetTiers = () => {
    setTierOverrides({});
    localStorage.removeItem('reference-tier-overrides-v1');
  };

  const importBatch = () => {
    try {
      const parsed = JSON.parse(importText);
      const list = Array.isArray(parsed) ? parsed : parsed.contacts ?? [];
      const stamped = list.map((c) => ({
        ...c,
        id: c.id ?? `import-${crypto.randomUUID().slice(0, 8)}`,
        tier: c.tier ?? 'secondary',
        source: c.source ?? 'manual',
      }));
      const next = [...newContacts, ...stamped];
      setNewContacts(next);
      writeLocalNewContacts(next);
      setImportText('');
    } catch {
      alert('Invalid JSON — paste an array of contacts or { contacts: [] }');
    }
  };

  const addOutcome = () => {
    const row = { id: crypto.randomUUID(), contact: '', company: '', interviewScheduled: 'No', notes: '' };
    const next = [...outcomes, row];
    setOutcomes(next);
    localStorage.setItem('referral-outcomes-v1', JSON.stringify(next));
  };

  const updateOutcome = (id, field, value) => {
    const next = outcomes.map((o) => (o.id === id ? { ...o, [field]: value } : o));
    setOutcomes(next);
    localStorage.setItem('referral-outcomes-v1', JSON.stringify(next));
  };

  return (
    <>
      <QuickReferenceForm onSaved={handleQuickAdd} />

      <div className="panel">
        <LinkToWindowsGuide compact />
      </div>

      <div className="panel">
        <h2>References & Warm Intros</h2>
        <p className="sub">Primary / secondary pool with inline edit, WhatsApp, and copy-to-phone workflow.</p>
        <div className="kpi-grid">
          <KpiCard value={contacts.length} label="Total References" />
          <KpiCard value={primary.length} label="Primary" />
          <KpiCard value={secondary.length} label="Secondary" />
          <KpiCard value={refs.whatsapp?.sourceFiles?.embeddedVcards ?? 0} label="vCards" />
        </div>
      </div>

      <div className="panel">
        <div className="reference-toolbar">
          <div>
            <h2>Reference Directory</h2>
            <p className="sub">{refs.whatsapp?.message ?? 'Search and edit inline. Tier moves are one click.'}</p>
          </div>
          <button type="button" className="btn btn-ghost" onClick={resetTiers} disabled={!Object.keys(tierOverrides).length}>
            Reset tiers
          </button>
        </div>
        <input
          className="search-bar full-width"
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search all references…"
        />
        <details className="import-batch">
          <summary>Bulk import JSON</summary>
          <textarea value={importText} onChange={(e) => setImportText(e.target.value)} placeholder='[{"name":"…","phone":"…"}]' rows={4} />
          <button type="button" className="btn btn-ghost" onClick={importBatch}>Import batch</button>
        </details>
      </div>

      <div className="panel reference-tier-panel primary">
        <h2>Primary <span className="count-chip">{primaryVisible.length}</span></h2>
        <EditableReferenceTable
          contacts={primaryVisible}
          tier="primary"
          onMove={moveContact}
          onFieldPatch={handleFieldPatch}
        />
      </div>

      <div className="panel reference-tier-panel secondary">
        <h2>Secondary <span className="count-chip">{secondaryVisible.length}</span></h2>
        <EditableReferenceTable
          contacts={secondaryVisible}
          tier="secondary"
          onMove={moveContact}
          onFieldPatch={handleFieldPatch}
        />
      </div>

      <div className="panel">
        <h2>Sriram Mama Referral Tree</h2>
        {refs.referralTreeImage && (
          <img className="referral-tree-img" src={refs.referralTreeImage} alt="Sriram Mama referral tree" />
        )}
        <div className="pipeline-summary">
          {(refs.sriramNetwork ?? []).map((company) => (
            <span key={company}>{company}</span>
          ))}
        </div>
      </div>

      <div className="panel">
        <h2>Referral Outcomes</h2>
        <div className="btn-row">
          <button type="button" className="btn btn-primary" onClick={addOutcome}>+ Add outcome</button>
        </div>
        {outcomes.length > 0 && (
          <div className="table-wrap" style={{ marginTop: '1rem' }}>
            <table>
              <thead>
                <tr><th>Contact</th><th>Company</th><th>Interview?</th><th>Notes</th></tr>
              </thead>
              <tbody>
                {outcomes.map((o) => (
                  <tr key={o.id}>
                    <td><input value={o.contact} onChange={(e) => updateOutcome(o.id, 'contact', e.target.value)} /></td>
                    <td><input value={o.company} onChange={(e) => updateOutcome(o.id, 'company', e.target.value)} /></td>
                    <td>
                      <select value={o.interviewScheduled} onChange={(e) => updateOutcome(o.id, 'interviewScheduled', e.target.value)}>
                        <option value="No">No</option>
                        <option value="Yes">Yes</option>
                        <option value="Pending">Pending</option>
                      </select>
                    </td>
                    <td><input value={o.notes} onChange={(e) => updateOutcome(o.id, 'notes', e.target.value)} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}
