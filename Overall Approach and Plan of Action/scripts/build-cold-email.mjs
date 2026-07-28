#!/usr/bin/env node
/** Build Meet Method cold-email app into public/cold-email/ */
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, '..');
const WORKSPACE = path.resolve(APP_ROOT, '..');
const COLD_EMAIL = path.join(WORKSPACE, 'cold DM mailing', 'Claude Cold email strategy');
const OUT = path.join(APP_ROOT, 'public', 'cold-email');

function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const name of fs.readdirSync(src)) {
    const s = path.join(src, name);
    const d = path.join(dest, name);
    if (fs.statSync(s).isDirectory()) copyDir(s, d);
    else fs.copyFileSync(s, d);
  }
}

if (!fs.existsSync(path.join(COLD_EMAIL, 'package.json'))) {
  console.warn('Cold email app not found — skipping cold-email build');
  process.exit(0);
}

console.log('Building cold email dashboard → public/cold-email/ …');
execSync('npm install', { cwd: COLD_EMAIL, stdio: 'inherit' });
execSync('npm run build', {
  cwd: COLD_EMAIL,
  stdio: 'inherit',
  env: { ...process.env, VITE_BASE: '/cold-email/' },
});

const dist = path.join(COLD_EMAIL, 'dist');
if (fs.existsSync(OUT)) fs.rmSync(OUT, { recursive: true, force: true });
copyDir(dist, OUT);
console.log('Cold email app copied to public/cold-email/');
