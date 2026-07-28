import fs from 'fs';
import path from 'path';
import { getJson, setJson } from './lib/storage.js';

const REF_OVERRIDES = 'references:overrides';
const REF_NEW = 'references:new';

function loadBaseContacts() {
  const candidates = [
    path.join(process.cwd(), 'public', 'referral-contacts.json'),
    path.join(process.cwd(), 'dist', 'referral-contacts.json'),
  ];
  for (const p of candidates) {
    try {
      const raw = JSON.parse(fs.readFileSync(p, 'utf8'));
      return raw.contacts ?? [];
    } catch {
      /* try next */
    }
  }
  return [];
}

function mergeForResponse(base, overrides, newList, tierOverrides) {
  const byId = new Map();
  for (const c of base) {
    const o = overrides[c.id] ?? {};
    byId.set(c.id, {
      ...c,
      ...o,
      tier: tierOverrides[c.id] ?? o.tier ?? c.tier ?? 'secondary',
    });
  }
  for (const c of newList) {
    if (!byId.has(c.id)) byId.set(c.id, c);
  }
  return Array.from(byId.values());
}

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PATCH, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') return res.status(200).end();

  const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : req.body ?? {};

  try {
    if (req.method === 'GET') {
      const overrides = await getJson(REF_OVERRIDES, {});
      const newList = await getJson(REF_NEW, []);
      const tierOverrides = overrides._tiers ?? {};
      const contacts = mergeForResponse(loadBaseContacts(), overrides, newList, tierOverrides);
      return res.status(200).json({ contacts, overrides, new: newList });
    }

    if (req.method === 'POST') {
      const contact = body;
      if (!contact?.name) return res.status(400).json({ error: 'name required' });
      const newList = await getJson(REF_NEW, []);
      newList.push(contact);
      await setJson(REF_NEW, newList);
      return res.status(201).json({ ok: true, contact });
    }

    if (req.method === 'PATCH') {
      const id = req.query.id;
      if (!id) return res.status(400).json({ error: 'id required' });
      const patch = body;
      const overrides = await getJson(REF_OVERRIDES, {});
      overrides[id] = { ...(overrides[id] ?? {}), ...patch };
      if (patch.tier) {
        overrides._tiers = { ...(overrides._tiers ?? {}), [id]: patch.tier };
      }
      await setJson(REF_OVERRIDES, overrides);
      return res.status(200).json({ ok: true });
    }

    return res.status(405).json({ error: 'Method not allowed' });
  } catch (e) {
    return res.status(500).json({ error: e.message });
  }
}
