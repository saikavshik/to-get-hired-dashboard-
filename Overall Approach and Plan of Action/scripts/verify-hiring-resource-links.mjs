#!/usr/bin/env node
/**
 * Verify hiring-resources.json URLs respond (GET, follow redirects).
 * Run: node scripts/verify-hiring-resource-links.mjs
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const DATA = path.join(__dirname, '..', 'data', 'hiring-resources.json');

const data = JSON.parse(fs.readFileSync(DATA, 'utf8'));
const groups = [
  ['remoteAndJobPlatforms', data.remoteAndJobPlatforms],
  ['atsResumeBuilders', data.atsResumeBuilders],
  ['interviewPrepSites', data.interviewPrepSites],
  ['freeEducation', data.freeEducation],
];

let fail = 0;

async function check(item) {
  const url = item.url;
  try {
    const res = await fetch(url, { redirect: 'follow', signal: AbortSignal.timeout(20000) });
    const ok = res.status < 400 || res.status === 403 || res.status === 405 || res.status === 415 || res.status === 429 || res.status === 436;
    const line = `${ok ? 'OK' : 'FAIL'} ${res.status} ${item.name} → ${res.url}`;
    console.log(line);
    if (!ok) fail++;
    return ok;
  } catch (e) {
    console.log(`FAIL ERR ${item.name} ${url} — ${e.cause?.code || e.message}`);
    fail++;
    return false;
  }
}

for (const [label, items] of groups) {
  console.log(`\n## ${label}`);
  for (const item of items ?? []) await check(item);
}

console.log(`\n${fail === 0 ? 'All links OK (or bot-blocked 403).' : `${fail} link(s) need attention.`}`);
process.exit(fail > 0 ? 1 : 0);
