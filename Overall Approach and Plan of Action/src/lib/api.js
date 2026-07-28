const OVERRIDES_KEY = 'references-overrides-v1';
const NEW_CONTACTS_KEY = 'references-new-v1';
const TIER_KEY = 'reference-tier-overrides-v1';
const ACTIVITY_LOCAL_KEY = 'activity-events-local-v1';

export function readLocalOverrides() {
  try {
    return JSON.parse(localStorage.getItem(OVERRIDES_KEY) ?? '{}');
  } catch {
    return {};
  }
}

export function writeLocalOverrides(data) {
  localStorage.setItem(OVERRIDES_KEY, JSON.stringify(data));
}

export function readLocalNewContacts() {
  try {
    return JSON.parse(localStorage.getItem(NEW_CONTACTS_KEY) ?? '[]');
  } catch {
    return [];
  }
}

export function writeLocalNewContacts(list) {
  localStorage.setItem(NEW_CONTACTS_KEY, JSON.stringify(list));
}

export function readTierOverrides() {
  try {
    return JSON.parse(localStorage.getItem(TIER_KEY) ?? '{}');
  } catch {
    return {};
  }
}

export function writeTierOverrides(data) {
  localStorage.setItem(TIER_KEY, JSON.stringify(data));
}

export function readLocalActivity() {
  try {
    return JSON.parse(localStorage.getItem(ACTIVITY_LOCAL_KEY) ?? '[]');
  } catch {
    return [];
  }
}

export function appendLocalActivity(event) {
  const list = readLocalActivity();
  list.unshift(event);
  localStorage.setItem(ACTIVITY_LOCAL_KEY, JSON.stringify(list.slice(0, 200)));
}

async function apiFetch(path, options = {}) {
  const res = await fetch(path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  });
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err || res.statusText);
  }
  return res.json();
}

export async function fetchReferencesFromApi() {
  return apiFetch('/api/references');
}

export async function patchReference(id, patch) {
  try {
    return await apiFetch(`/api/references?id=${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: JSON.stringify(patch),
    });
  } catch {
    const overrides = readLocalOverrides();
    overrides[id] = { ...(overrides[id] ?? {}), ...patch };
    writeLocalOverrides(overrides);
    if (patch.tier) {
      const tiers = readTierOverrides();
      tiers[id] = patch.tier;
      writeTierOverrides(tiers);
    }
    return { ok: true, local: true };
  }
}

export async function postReference(contact) {
  try {
    return await apiFetch('/api/references', {
      method: 'POST',
      body: JSON.stringify(contact),
    });
  } catch {
    const list = readLocalNewContacts();
    list.push(contact);
    writeLocalNewContacts(list);
    return { ok: true, local: true, contact };
  }
}

export async function fetchActivityFeed() {
  try {
    return await apiFetch('/api/activity');
  } catch {
    return { events: readLocalActivity(), source: 'local' };
  }
}

export async function postActivity(event) {
  try {
    return await apiFetch('/api/activity', {
      method: 'POST',
      body: JSON.stringify(event),
    });
  } catch {
    appendLocalActivity({ ...event, at: event.at ?? new Date().toISOString() });
    return { ok: true, local: true };
  }
}

export function mergeContacts(baseContacts, overrides, newContacts, tierOverrides) {
  const byId = new Map();
  for (const c of baseContacts ?? []) {
    const o = overrides[c.id] ?? {};
    byId.set(c.id, {
      ...c,
      ...o,
      phones: o.phones ?? c.phones ?? [],
      emails: o.emails ?? c.emails ?? [],
      urls: o.urls ?? c.urls ?? [],
      tier: tierOverrides[c.id] ?? o.tier ?? c.tier ?? (c.status === 'active' ? 'primary' : 'secondary'),
    });
  }
  for (const c of newContacts ?? []) {
    if (!byId.has(c.id)) byId.set(c.id, c);
  }
  return Array.from(byId.values());
}
