#!/usr/bin/env node
/**
 * Log activity events for the master dashboard feed.
 * Usage:
 *   node scripts/log-activity.mjs --agent cursor --channel references --message "Updated contacts"
 *   node scripts/log-activity.mjs --agent outreach-agent --channel email --status completed --message "Batch sent"
 */
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, '..');
const DATA_FILE = path.join(APP_ROOT, 'data', 'kv-store.json');
const ACTIVITY_KEY = 'activity:events';

function parseArgs(argv) {
  const out = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const key = a.slice(2);
      const next = argv[i + 1];
      if (next && !next.startsWith('--')) {
        out[key] = next;
        i++;
      } else {
        out[key] = true;
      }
    }
  }
  return out;
}

function readStore() {
  try {
    return JSON.parse(fs.readFileSync(DATA_FILE, 'utf8'));
  } catch {
    return {};
  }
}

function writeStore(store) {
  const dir = path.dirname(DATA_FILE);
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(DATA_FILE, JSON.stringify(store, null, 2), 'utf8');
}

function appendLocal(event) {
  const store = readStore();
  const list = store[ACTIVITY_KEY] ?? [];
  list.unshift(event);
  store[ACTIVITY_KEY] = list.slice(0, 500);
  writeStore(store);
}

async function postRemote(event) {
  const url = process.env.DASHBOARD_API_URL ?? process.env.VERCEL_URL;
  if (!url) return false;
  const base = url.startsWith('http') ? url : `https://${url}`;
  try {
    const res = await fetch(`${base}/api/activity`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(event),
    });
    return res.ok;
  } catch {
    return false;
  }
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (!args.message) {
    console.error('Usage: node scripts/log-activity.mjs --agent <name> --channel <ch> --message <text>');
    process.exit(1);
  }

  const event = {
    at: new Date().toISOString(),
    agent: args.agent ?? 'cursor-agent',
    channel: args.channel ?? 'general',
    vertical: args.vertical ?? args.channel ?? 'general',
    status: args.status ?? 'completed',
    message: args.message,
  };

  appendLocal(event);
  const remote = await postRemote(event);
  console.log(`Activity logged: [${event.agent}] ${event.message}${remote ? ' (synced to API)' : ''}`);
}

main();
