#!/usr/bin/env node
/** Local API server for dev — mirrors Vercel /api routes on port 3001 */
import http from 'http';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const PORT = 3001;

async function handleReferences(req, res, body, query) {
  const handler = await import(path.join(ROOT, 'api', 'references.js'));
  const mockReq = {
    method: req.method,
    query,
    body: body ? JSON.parse(body) : {},
  };
  const mockRes = {
    statusCode: 200,
    headers: {},
    setHeader(k, v) { this.headers[k] = v; },
    status(code) { this.statusCode = code; return this; },
    json(obj) {
      res.writeHead(this.statusCode, { ...this.headers, 'Content-Type': 'application/json' });
      res.end(JSON.stringify(obj));
    },
    end() { res.end(); },
  };
  await handler.default(mockReq, mockRes);
}

async function handleActivity(req, res, body) {
  const handler = await import(path.join(ROOT, 'api', 'activity.js'));
  const mockReq = { method: req.method, body: body ? JSON.parse(body) : {} };
  const mockRes = {
    statusCode: 200,
    headers: {},
    setHeader(k, v) { this.headers[k] = v; },
    status(code) { this.statusCode = code; return this; },
    json(obj) {
      res.writeHead(this.statusCode, { ...this.headers, 'Content-Type': 'application/json' });
      res.end(JSON.stringify(obj));
    },
    end() { res.end(); },
  };
  await handler.default(mockReq, mockRes);
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://localhost:${PORT}`);
  let body = '';
  for await (const chunk of req) body += chunk;

  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PATCH, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') {
    res.writeHead(200);
    return res.end();
  }

  process.chdir(ROOT);

  try {
    if (url.pathname === '/api/references') {
      const query = Object.fromEntries(url.searchParams);
      return await handleReferences(req, res, body, query);
    }
    if (url.pathname === '/api/activity') {
      return await handleActivity(req, res, body);
    }
    res.writeHead(404);
    res.end('Not found');
  } catch (e) {
    res.writeHead(500);
    res.end(e.message);
  }
});

server.listen(PORT, () => {
  console.log(`Local API http://localhost:${PORT}`);
});
