import fs from 'fs';
import path from 'path';
import { appendActivity, getJson } from './lib/storage.js';

const ACTIVITY_KEY = 'activity:events';

function readJsonlTail(filePath, max = 100) {
  try {
    const text = fs.readFileSync(filePath, 'utf8');
    return text
      .trim()
      .split(/\r?\n/)
      .filter(Boolean)
      .slice(-max)
      .map((line) => JSON.parse(line))
      .reverse();
  } catch {
    return [];
  }
}

function readSnapshotActivity() {
  const candidates = [
    path.join(process.cwd(), 'public', 'workspace-snapshot.json'),
    path.join(process.cwd(), 'dist', 'workspace-snapshot.json'),
  ];
  for (const p of candidates) {
    try {
      const snap = JSON.parse(fs.readFileSync(p, 'utf8'));
      return snap.activityFeed ?? [];
    } catch {
      /* continue */
    }
  }
  return [];
}

export default async function handler(req, res) {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') return res.status(200).end();

  const body = typeof req.body === 'string' ? JSON.parse(req.body || '{}') : req.body ?? {};

  try {
    if (req.method === 'GET') {
      const kvEvents = await getJson(ACTIVITY_KEY, []);
      const snapshotEvents = readSnapshotActivity();
      const workspace = path.join(process.cwd(), '..');
      const jsonlPath = path.join(workspace, 'outreach-agent', 'outreach_events.jsonl');
      const jsonlEvents = readJsonlTail(jsonlPath, 50).map((e) => ({
        at: e.at,
        agent: 'outreach-agent',
        channel: e.channel?.toLowerCase() ?? 'outreach',
        status: e.type?.includes('QUEUED') ? 'queued' : 'completed',
        message: `${e.type}: ${e.contact ?? ''} @ ${e.company ?? ''}`,
        vertical: e.channel === 'EMAIL' ? 'email' : 'linkedin',
      }));

      const merged = [...kvEvents, ...snapshotEvents, ...jsonlEvents]
        .sort((a, b) => new Date(b.at) - new Date(a.at))
        .slice(0, 200);

      return res.status(200).json({ events: merged });
    }

    if (req.method === 'POST') {
      const payload = body;
      const event = {
        at: payload.at ?? new Date().toISOString(),
        agent: payload.agent ?? 'cursor-agent',
        channel: payload.channel ?? 'general',
        status: payload.status ?? 'completed',
        message: payload.message ?? '',
        vertical: payload.vertical ?? payload.channel ?? 'general',
      };
      await appendActivity(event);
      return res.status(201).json({ ok: true, event });
    }

    return res.status(405).json({ error: 'Method not allowed' });
  } catch (e) {
    return res.status(500).json({ error: e.message });
  }
}
