import fs from 'fs';
import path from 'path';

const STORE_PATH = path.join(process.cwd(), 'data', 'kv-store.json');

function readFileStore() {
  try {
    return JSON.parse(fs.readFileSync(STORE_PATH, 'utf8'));
  } catch {
    return { references: { overrides: {}, new: [] }, activity: [] };
  }
}

function writeFileStore(data) {
  const dir = path.dirname(STORE_PATH);
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(STORE_PATH, JSON.stringify(data, null, 2), 'utf8');
}

async function getKv() {
  if (process.env.KV_REST_API_URL && process.env.KV_REST_API_TOKEN) {
    try {
      const { kv } = await import('@vercel/kv');
      return kv;
    } catch {
      return null;
    }
  }
  return null;
}

export async function getJson(key, fallback) {
  const kv = await getKv();
  if (kv) {
    const val = await kv.get(key);
    return val ?? fallback;
  }
  const store = readFileStore();
  return store[key] ?? fallback;
}

export async function setJson(key, value) {
  const kv = await getKv();
  if (kv) {
    await kv.set(key, value);
    return;
  }
  const store = readFileStore();
  store[key] = value;
  writeFileStore(store);
}

export async function appendActivity(event) {
  const key = 'activity:events';
  const list = await getJson(key, []);
  list.unshift(event);
  await setJson(key, list.slice(0, 500));
}
