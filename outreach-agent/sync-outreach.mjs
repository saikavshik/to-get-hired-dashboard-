#!/usr/bin/env node
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORKSPACE = path.resolve(HERE, '..');
const SOURCE = path.join(WORKSPACE, 'Lead_Gen_Outreach_July2026.md');
const LINKEDIN_SOURCE_DIR = path.join(WORKSPACE, 'Linked In -Outreach -DM & IDs');
const EMAIL_QUEUE = path.join(HERE, 'Queue_Email.json');
const LINKEDIN_QUEUE = path.join(HERE, 'Queue_LinkedIn.json');
const EVENTS = path.join(HERE, 'outreach_events.jsonl');
const TELEMETRY = path.join(HERE, 'telemetry.json');
const CANDIDATE_EMAIL = 'vsaikavshik2004@gmail.com';

function readText(file) {
  try {
    return fs.readFileSync(file, 'utf8');
  } catch {
    return '';
  }
}

function readJson(file, fallback) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch {
    return fallback;
  }
}

function writeJson(file, value) {
  fs.writeFileSync(file, `${JSON.stringify(value, null, 2)}\n`, 'utf8');
}

function listMarkdownFiles(dir) {
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return listMarkdownFiles(full);
    return entry.isFile() && entry.name.toLowerCase().endsWith('.md') ? [full] : [];
  });
}

function normalizeLinkedInUrl(url) {
  try {
    const parsed = new URL(url);
    if (!parsed.hostname.toLowerCase().endsWith('linkedin.com')) return '';
    parsed.hostname = 'www.linkedin.com';
    parsed.protocol = 'https:';
    parsed.search = '';
    parsed.hash = '';
    parsed.pathname = parsed.pathname.replace(/\/+$/, '');
    return parsed.toString();
  } catch {
    return '';
  }
}

function clean(value = '') {
  return value
    .replace(/\*\*/g, '')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}

function shortRole(role) {
  const value = clean(role)
    .replace(/^Open role:\s*/i, '')
    .replace(/\s+[–—-]\s+.*$/, '')
    .slice(0, 92);
  if (/^(no|none|not confirmed|weakest|closest|monitor)\b/i.test(value)) return '';
  return value;
}

function profileId(url) {
  const normalized = normalizeLinkedInUrl(url);
  const match = normalized.match(/linkedin\.com\/in\/([^/?#]+)/i);
  return match?.[1]?.toLowerCase() ?? crypto.createHash('sha1').update(normalized).digest('hex').slice(0, 16);
}

function sourceLabel(file) {
  return path.relative(WORKSPACE, file).replace(/\\/g, '/');
}

function parseMarkdown(file) {
  const text = readText(file);
  const lines = text.split(/\r?\n/);
  let company = '';
  let tier = '';
  let openRole = '';
  const linkedin = [];
  const emails = [];

  for (const line of lines) {
    const tierMatch = line.match(/^##\s+(Tier[^#]+)$/i);
    if (tierMatch) {
      tier = clean(tierMatch[1]);
      company = '';
      openRole = '';
      continue;
    }

    const companyMatch = line.match(/^###\s+(.+)$/);
    if (companyMatch) {
      company = clean(companyMatch[1]);
      openRole = '';
      continue;
    }

    const roleMatch = line.match(/^(?:-\s*)?(?:\*\*)?Open role:(?:\*\*)?\s*(.+)$/i);
    if (roleMatch) {
      openRole = clean(roleMatch[1]);
      continue;
    }

    const linkedInMatch = line.match(
      /^-\s+\*{0,2}([^*–—\n]+?)\*{0,2}\s+[–—-]\s+(.+?)\s+[–—-]\s+\[[^\]]*LinkedIn[^\]]*\]\((https?:\/\/[^)]+linkedin\.com\/in\/[^)]+)\)/i,
    );
    if (company && linkedInMatch) {
      const url = normalizeLinkedInUrl(linkedInMatch[3]);
      if (url) {
        linkedin.push({
          name: clean(linkedInMatch[1]),
          title: clean(linkedInMatch[2]),
          company,
          tier,
          openRole,
          profileUrl: url,
          sourceFile: sourceLabel(file),
        });
      }
    }

    if (company && /^-\s+/.test(line)) {
      const addressMatches = [...line.matchAll(/\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/gi)];
      for (const match of addressMatches) {
        const email = match[0].toLowerCase();
        if (email === CANDIDATE_EMAIL) continue;
        const before = clean(line.slice(0, match.index));
        let name = before.split(/\s+[–—-]\s+/)[0].replace(/^-\s*/, '').trim();
        if (email === 'apaccampusrecruitment@blackrock.com') name = 'APAC Campus Recruitment Team';
        emails.push({
          name,
          email,
          company,
          tier,
          openRole,
          sourceFile: sourceLabel(file),
        });
      }
    }
  }

  return { linkedin, emails };
}

function truncate(text, limit) {
  if (text.length <= limit) return text;
  return `${text.slice(0, limit - 1).trimEnd()}…`;
}

function draftsFor(lead) {
  const firstName = lead.name.split(/\s+/)[0];
  const role = shortRole(lead.liveRole?.title ?? lead.openRole ?? lead.roleVerification?.title);
  const rolePhrase = role
    ? role.replace(/\s+/g, ' ').slice(0, 48)
    : 'Business Analyst or Growth Marketing';
  const fact = lead.profileFacts?.[0]
    ? truncate(lead.profileFacts[0].replace(/^Current (LinkedIn )?profile confirms /i, '').replace(/\.$/, ''), 42)
    : `your TA work at ${lead.company}`;

  const connectionNote = truncate(
    `Hi ${firstName} — ${fact} stood out. 2026 AI/ML grad seeking referral for ${rolePhrase} at ${lead.company}. Worth connecting?`,
    200,
  );

  const initialDm = truncate(
    `Thanks for connecting, ${firstName}. I’m graduating 2026 (B.Tech AI/ML) and hoping for a referral into ${rolePhrase} at ${lead.company}. Proof: Rs.40K test → 150+ leads, Rs.2.75Cr pipeline, 54% CPL cut. Could you refer me or point me to the right recruiter?`,
    400,
  );

  const followUpDm = truncate(
    `Hi ${firstName} — quick follow-up. Happy to share a one-page on the Rs.40K → Rs.2.75Cr experiment if useful for a ${lead.company} referral. Worth sending over?`,
    400,
  );

  return { connectionNote, initialDm, followUpDm };
}

function emailDraftFor(lead) {
  const subject = lead.company === 'BlackRock'
    ? 'India analyst route — 2026 AI/ML founder'
    : `${lead.company} early-career fit — AI/ML founder`;
  const greeting = lead.name && !/^also has/i.test(lead.name)
    ? `Dear ${lead.name},`
    : 'Dear Hiring Team,';
  const body = `${greeting}

I’m a 2026 B.Tech CS (AI/ML) graduate from Presidency University Bengaluru and founder of QD & Co. LLP. Across 500+ B2B clients and 10,000+ projects, I’ve combined analytics, GTM execution, and operations; most recently I reduced CPL from ₹580 to ₹266 and built a ₹2.75 Cr+ pipeline from a ₹40K test.

I reviewed ${lead.company}’s current early-career routes rather than assuming an older requisition is still active. Is there an India-based analyst, analytics, product strategy, growth, or business-management route appropriate for a 2026 graduate?

I’d be grateful for the right program or team contact. My resume is attached.

Regards,
V. Sai Kavshik
vsaikavshik2004@gmail.com
linkedin.com/in/v-s-kavshik`;
  return {
    emailSubject: subject,
    emailBody: body,
    emailWordCount: body.trim().split(/\s+/).length,
    attachmentPath: path.join(WORKSPACE, 'Latest VSaiKavshik_ATS_Polished_CV.pdf'),
  };
}

function priorityFor(lead) {
  const opening = lead.liveRole
    ? `${lead.liveRole.title ?? ''} ${lead.liveRole.jobId ?? ''} ${lead.liveRole.location ?? ''} ${lead.liveRole.requirements ?? ''}`
    : lead.roleVerification
      ? `${lead.roleVerification.result ?? ''} ${lead.roleVerification.title ?? ''}`
      : (lead.openRole ?? '');
  const context = `${opening} ${lead.title ?? ''}`;
  let score = 40;
  const reasons = [];
  const hasFreshnessRisk = /no confirmed|none confirmed|skews senior|4\+ yrs|weakest|uncertain/i.test(opening);

  if (/strongest confirmed fit|futureforce|class of 2026|freshers welcome|apprenticeship|campus-hire/i.test(opening)) {
    score += 35;
    reasons.push('campus or 2026-aligned opening');
  } else if (!hasFreshnessRisk && /confirmed live|business analyst|research associate|associate|analyst/i.test(opening)) {
    score += 24;
    reasons.push('live or analyst-level opening');
  }
  if (/talent acquisition|recruit|university|early career|hiring/i.test(lead.title ?? '')) {
    score += 12;
    reasons.push('direct hiring contact');
  }
  if (/bengaluru|bangalore/i.test(context)) {
    score += 6;
    reasons.push('Bengaluru alignment');
  }
  if (hasFreshnessRisk) {
    score -= 22;
    reasons.push('role freshness or seniority risk');
  }

  return {
    priorityScore: Math.max(0, Math.min(100, score)),
    priorityReason: reasons.join('; ') || 'relevant named contact',
  };
}

function appendEvent(event) {
  fs.appendFileSync(EVENTS, `${JSON.stringify({ at: new Date().toISOString(), ...event })}\n`, 'utf8');
}

function mergeQueue(existing, incoming, channel) {
  const existingById = new Map(existing.map((row) => [row.id, row]));
  const seen = new Set();
  const merged = incoming.map((row) => {
    const id = channel === 'LINKEDIN'
      ? `linkedin:${profileId(row.profileUrl)}`
      : `email:${crypto.createHash('sha1').update(row.email).digest('hex').slice(0, 16)}`;
    seen.add(id);
    const previous = existingById.get(id);
    const base = {
      id,
      channel,
      status: 'QUEUED',
      addedAt: new Date().toISOString(),
      lastSeenAt: new Date().toISOString(),
      sentAt: null,
      repliedAt: null,
      followUpSentAt: null,
      error: null,
      ...row,
    };
    Object.assign(base, priorityFor(base));
    if (channel === 'LINKEDIN') Object.assign(base, draftsFor(base));
    if (channel === 'EMAIL') Object.assign(base, emailDraftFor(base));
    const next = previous
      ? { ...base, ...previous, ...row, lastSeenAt: new Date().toISOString() }
      : base;
    if (channel === 'LINKEDIN') {
      const refreshed = draftsFor(next);
      if (previous?.nameEdited) {
        next.name = previous.name;
        next.nameEdited = true;
      }
      if (previous?.companyEdited) {
        next.company = previous.company;
        next.companyEdited = true;
      }
      const hasVerifiedPriority = previous?.profileVerification
        && Number.isFinite(previous.priorityScore)
        && typeof previous.priorityReason === 'string'
        && previous.priorityReason.trim();
      if (hasVerifiedPriority) {
        next.priorityScore = previous.priorityScore;
        next.priorityReason = previous.priorityReason;
      } else {
        Object.assign(next, priorityFor(next));
      }
      next.connectionNote = previous?.connectionNoteEdited ? previous.connectionNote : refreshed.connectionNote;
      next.initialDm = previous?.initialDmEdited ? previous.initialDm : refreshed.initialDm;
      next.followUpDm = previous?.followUpDmEdited ? previous.followUpDm : refreshed.followUpDm;
    }
    if (channel === 'EMAIL') {
      const refreshed = emailDraftFor(next);
      next.emailSubject = previous?.emailDraftEdited ? previous.emailSubject : refreshed.emailSubject;
      next.emailBody = previous?.emailDraftEdited ? previous.emailBody : refreshed.emailBody;
      next.emailWordCount = next.emailBody.trim().split(/\s+/).length;
      next.attachmentPath = previous?.attachmentPath ?? refreshed.attachmentPath;
    }
    if (!previous) appendEvent({ type: 'LEAD_QUEUED', channel, leadId: id, company: row.company, contact: row.name });
    return next;
  });

  for (const previous of existing) {
    if (!seen.has(previous.id) && !['SENT', 'REPLIED', 'INTERVIEW', 'FOLLOW_UP_SENT'].includes(previous.status)) {
      merged.push({ ...previous, status: 'SOURCE_REMOVED', lastSeenAt: previous.lastSeenAt ?? null });
      if (previous.status !== 'SOURCE_REMOVED') {
        appendEvent({ type: 'SOURCE_REMOVED', channel, leadId: previous.id, company: previous.company, contact: previous.name });
      }
    } else if (!seen.has(previous.id)) {
      merged.push(previous);
    }
  }
  const statusRank = {
    DRAFT_CREATED: 0,
    DRAFT_READY: 1,
    QUEUED: 2,
    FOLLOW_UP_DUE: 3,
    SENT: 4,
    FOLLOW_UP_SENT: 5,
    REPLIED: 6,
    INTERVIEW: 7,
  };
  return merged.sort((a, b) => {
    const byStatus = (statusRank[a.status] ?? 20) - (statusRank[b.status] ?? 20);
    if (byStatus !== 0) return byStatus;
    return (b.priorityScore ?? 0) - (a.priorityScore ?? 0);
  });
}

function dedupe(rows, keyFn) {
  const merged = new Map();
  for (const row of rows) {
    const key = keyFn(row);
    const previous = merged.get(key);
    if (!previous) {
      merged.set(key, { ...row, sourceFiles: [row.sourceFile] });
      continue;
    }
    const sourceFiles = [...new Set([...(previous.sourceFiles ?? [previous.sourceFile]), row.sourceFile])];
    merged.set(key, {
      ...row,
      ...previous,
      title: (previous.title?.length ?? 0) >= (row.title?.length ?? 0) ? previous.title : row.title,
      openRole: (previous.openRole?.length ?? 0) >= (row.openRole?.length ?? 0) ? previous.openRole : row.openRole,
      tier: previous.tier || row.tier,
      sourceFiles,
    });
  }
  return [...merged.values()];
}

function followUpEligible(row, now) {
  if (!row.sentAt || row.repliedAt || row.followUpSentAt || row.error) return false;
  return now.getTime() - new Date(row.sentAt).getTime() >= 24 * 60 * 60 * 1000;
}

function buildTelemetry(emailQueue, linkedinQueue) {
  const all = [...emailQueue, ...linkedinQueue];
  const now = new Date();
  const count = (channel, predicate) => all.filter((row) => (!channel || row.channel === channel) && predicate(row)).length;
  return {
    generatedAt: now.toISOString(),
    source: sourceLabel(SOURCE),
    monitoredDirectory: sourceLabel(LINKEDIN_SOURCE_DIR),
    totals: {
      queued: count(null, (row) => row.status === 'QUEUED'),
      draftReady: count(null, (row) => row.status === 'DRAFT_READY'),
      draftCreated: count(null, (row) => row.status === 'DRAFT_CREATED'),
      actionable: count(null, (row) => row.status === 'DRAFT_READY' || row.status === 'QUEUED'),
      sent: count(null, (row) => Boolean(row.sentAt)),
      followUpEligible: count(null, (row) => followUpEligible(row, now)),
      followUpSent: count(null, (row) => Boolean(row.followUpSentAt)),
      replied: count(null, (row) => Boolean(row.repliedAt)),
      interviews: count(null, (row) => row.status === 'INTERVIEW'),
      errors: count(null, (row) => Boolean(row.error)),
      staleContacts: count(null, (row) => row.status === 'STALE_CONTACT'),
    },
    email: {
      total: count('EMAIL', () => true),
      queued: count('EMAIL', (row) => row.status === 'QUEUED'),
      draftReady: count('EMAIL', (row) => row.status === 'DRAFT_READY'),
      draftCreated: count('EMAIL', (row) => row.status === 'DRAFT_CREATED'),
      sent: count('EMAIL', (row) => Boolean(row.sentAt)),
      replied: count('EMAIL', (row) => Boolean(row.repliedAt)),
      errors: count('EMAIL', (row) => Boolean(row.error)),
    },
    linkedin: {
      total: count('LINKEDIN', () => true),
      queued: count('LINKEDIN', (row) => row.status === 'QUEUED'),
      draftReady: count('LINKEDIN', (row) => row.status === 'DRAFT_READY'),
      sent: count('LINKEDIN', (row) => Boolean(row.sentAt)),
      followUpEligible: count('LINKEDIN', (row) => followUpEligible(row, now)),
      followUpSent: count('LINKEDIN', (row) => Boolean(row.followUpSentAt)),
      replied: count('LINKEDIN', (row) => Boolean(row.repliedAt)),
      errors: count('LINKEDIN', (row) => Boolean(row.error)),
      staleContacts: count('LINKEDIN', (row) => row.status === 'STALE_CONTACT'),
    },
    rules: {
      followUp: 'sentAt exists + no reply + no error + 24 hours elapsed + no prior follow-up',
      externalSend: 'Requires action-time user confirmation in LinkedIn or email.',
      connectionNoteMaxCharacters: 200,
      initialDmTargetCharacters: 400,
    },
  };
}

function sync() {
  const parsed = [SOURCE, ...listMarkdownFiles(LINKEDIN_SOURCE_DIR)].map(parseMarkdown);
  const linkedinIncoming = dedupe(parsed.flatMap((part) => part.linkedin), (row) => profileId(row.profileUrl));
  const emailIncoming = dedupe(parsed.flatMap((part) => part.emails), (row) => row.email.toLowerCase());
  const emailQueue = mergeQueue(readJson(EMAIL_QUEUE, []), emailIncoming, 'EMAIL');
  const linkedinQueue = mergeQueue(readJson(LINKEDIN_QUEUE, []), linkedinIncoming, 'LINKEDIN');
  writeJson(EMAIL_QUEUE, emailQueue);
  writeJson(LINKEDIN_QUEUE, linkedinQueue);
  writeJson(TELEMETRY, buildTelemetry(emailQueue, linkedinQueue));
  return { emailQueue, linkedinQueue };
}

function transition(leadId, status, options) {
  const queueFile = leadId.startsWith('linkedin:') ? LINKEDIN_QUEUE : EMAIL_QUEUE;
  const queue = readJson(queueFile, []);
  const index = queue.findIndex((row) => row.id === leadId);
  if (index < 0) throw new Error(`Unknown lead id: ${leadId}`);
  const previous = queue[index];
  const now = new Date().toISOString();
  let patch = {};
  if (options.patchFile) {
    const patchPath = path.resolve(options.patchFile);
    const allowedKeys = new Set([
      'name',
      'nameEdited',
      'company',
      'companyEdited',
      'profileHeadline',
      'profileLocation',
      'profileFacts',
      'profileVerification',
      'contactVerification',
      'roleVerification',
      'liveRole',
      'connectionNote',
      'connectionNoteEdited',
      'initialDm',
      'initialDmEdited',
      'followUpDm',
      'followUpDmEdited',
      'emailSubject',
      'emailBody',
      'emailWordCount',
      'emailDraftEdited',
      'attachmentPath',
      'priorityScore',
      'priorityReason',
    ]);
    const requestedPatch = readJson(patchPath, null);
    if (!requestedPatch || Array.isArray(requestedPatch) || typeof requestedPatch !== 'object') {
      throw new Error(`Patch file must contain a JSON object: ${patchPath}`);
    }
    const invalidKeys = Object.keys(requestedPatch).filter((key) => !allowedKeys.has(key));
    if (invalidKeys.length) {
      throw new Error(`Unsupported transition patch fields: ${invalidKeys.join(', ')}`);
    }
    patch = requestedPatch;
  }
  const next = { ...previous, ...patch, status, updatedAt: now };
  if (Object.hasOwn(patch, 'emailBody')) {
    next.emailWordCount = next.emailBody.trim().split(/\s+/).length;
  }
  if (status === 'SENT' && !next.sentAt) next.sentAt = options.sentAt ?? now;
  if (status === 'REPLIED' && !next.repliedAt) next.repliedAt = options.repliedAt ?? now;
  if (status === 'FOLLOW_UP_SENT' && !next.followUpSentAt) next.followUpSentAt = options.followUpSentAt ?? now;
  if (status === 'ERROR') next.error = options.error ?? 'Unspecified error';
  if (status !== 'ERROR' && options.clearError) next.error = null;
  if (options.gmailDraftId) next.gmailDraftId = options.gmailDraftId;
  queue[index] = next;
  writeJson(queueFile, queue);
  const emailQueue = readJson(EMAIL_QUEUE, []);
  const linkedinQueue = readJson(LINKEDIN_QUEUE, []);
  writeJson(TELEMETRY, buildTelemetry(emailQueue, linkedinQueue));
  appendEvent({
    type: status,
    channel: next.channel,
    leadId,
    company: next.company,
    contact: next.name,
    fromStatus: previous.status,
    patchedFields: Object.keys(patch),
  });
}

const [command = 'sync', leadId, status, ...optionArgs] = process.argv.slice(2);
const options = Object.fromEntries(optionArgs.map((arg) => {
  const [key, ...rest] = arg.replace(/^--/, '').split('=');
  return [key.replace(/-([a-z])/g, (_, letter) => letter.toUpperCase()), rest.join('=') || true];
}));

if (command === 'transition') {
  if (!leadId || !status) {
    throw new Error('Usage: sync-outreach.mjs transition <lead-id> <status> [--sent-at=ISO] [--patch-file=PATH]');
  }
  transition(leadId, status.toUpperCase(), options);
} else if (command === 'sync') {
  const result = sync();
  console.log(JSON.stringify({
    emailLeads: result.emailQueue.length,
    linkedinLeads: result.linkedinQueue.length,
    telemetry: TELEMETRY,
  }));
} else {
  throw new Error(`Unknown command: ${command}`);
}
