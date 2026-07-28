#!/usr/bin/env node
/**
 * Copies To Get Hired workspace files into public/workspace/ for static hosting.
 * Excludes node_modules, build caches, chrome profiles, and huge temp logs.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, '..');
const WORKSPACE = path.resolve(APP_ROOT, '..');
const DEST = path.join(APP_ROOT, 'public', 'workspace');

const SKIP_DIR = /(?:^|[\\/])(node_modules|\.next|chrome-profile|\.git|dist|\.vite)(?:[\\/]|$)|Overall Approach and Plan of Action[\\/]public(?:[\\/]|$)|followup_bodies(?:[\\/]|$)/i;
const SKIP_FILE = /(?:^|[\\/])tmp_|\.hot-update\.|\.webpack\.|\.err\.log|\.out\.log$|(?:^|[\\/])_cv_/i;
const ALLOW_EXT = new Set([
  '.md', '.json', '.csv', '.html', '.pdf', '.txt', '.png', '.svg', '.jpg', '.jpeg',
  '.webp', '.yaml', '.yml',
]);
const MAX_FILE_BYTES = 15 * 1024 * 1024;

let copied = 0;
let skipped = 0;
let bytes = 0;

function shouldCopyFile(filePath, name) {
  if (SKIP_FILE.test(filePath)) return false;
  const ext = path.extname(name).toLowerCase();
  if (!ALLOW_EXT.has(ext)) return false;
  try {
    const size = fs.statSync(filePath).size;
    if (size > MAX_FILE_BYTES) {
      console.warn('skip large', filePath, size);
      skipped++;
      return false;
    }
  } catch {
    return false;
  }
  return true;
}

function walk(srcDir, rel = '') {
  if (SKIP_DIR.test(srcDir)) return;
  let entries;
  try {
    entries = fs.readdirSync(srcDir, { withFileTypes: true });
  } catch {
    return;
  }
  for (const entry of entries) {
    const relPath = rel ? `${rel}/${entry.name}` : entry.name;
    const src = path.join(srcDir, entry.name);
    if (entry.isDirectory()) {
      if (SKIP_DIR.test(src)) continue;
      walk(src, relPath);
    } else if (shouldCopyFile(src, entry.name)) {
      const out = path.join(DEST, relPath);
      fs.mkdirSync(path.dirname(out), { recursive: true });
      fs.copyFileSync(src, out);
      copied++;
      bytes += fs.statSync(src).size;
    }
  }
}

function main() {
  console.log('Copying workspace assets to public/workspace/ …');
  console.log('Source:', WORKSPACE);
  if (fs.existsSync(DEST)) fs.rmSync(DEST, { recursive: true, force: true });
  fs.mkdirSync(DEST, { recursive: true });
  walk(WORKSPACE);
  const manifest = {
    generatedAt: new Date().toISOString(),
    sourceRoot: 'To Get Hired',
    filesCopied: copied,
    bytesTotal: bytes,
    note: 'Excludes node_modules, .next, chrome-profile, files > 15MB',
  };
  fs.writeFileSync(path.join(DEST, '_manifest.json'), JSON.stringify(manifest, null, 2));
  console.log(`Done: ${copied} files, ${(bytes / 1024 / 1024).toFixed(1)} MB (${skipped} skipped)`);
}

main();
