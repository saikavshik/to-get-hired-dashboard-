#!/usr/bin/env node
/**
 * Aggregates workspace data into public/workspace-snapshot.json
 * Run from: Overall Approach and Plan of Action/
 */
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, '..');
const WORKSPACE = path.resolve(APP_ROOT, '..');

const PATHS = {
  careerPages: path.join(WORKSPACE, 'Company Careers page applications'),
  portalApps: path.join(WORKSPACE, 'Job portal applications'),
  dbSnapshot: path.join(WORKSPACE, 'applications', 'db_snapshot.json'),
  portalsCatalog: path.join(WORKSPACE, 'applications', 'job_portals_catalog.json'),
  needsHuman: path.join(WORKSPACE, 'applications', 'needs_human_application_queue.json'),
  outreachQueue: path.join(WORKSPACE, 'cold DM mailing', 'outreach_queue.json'),
  outreachState: path.join(WORKSPACE, 'cold DM mailing', 'outreach_state.json'),
  immediateSendProgress: path.join(WORKSPACE, 'cold DM mailing', 'outreach_batch_immediate_2026-07-25', 'send_progress.json'),
  deliveryRecovery: path.join(WORKSPACE, 'cold DM mailing', 'outreach_batch_immediate_2026-07-25', 'delivery_recovery_summary.json'),
  followup24h: path.join(WORKSPACE, 'cold DM mailing', 'outreach_batch_immediate_2026-07-25', 'followup_24h_summary.json'),
  hrContacts: path.join(WORKSPACE, 'cold DM mailing', 'HR_Contact_List.enriched.csv'),
  certDashboard: path.join(WORKSPACE, 'courses and certifications', 'Certification_Master_Dashboard.md'),
  questionBank: path.join(WORKSPACE, 'question bank interview prep', 'AI_GTM_Growth_Operator_Question_Bank.md'),
  consolidated: path.join(WORKSPACE, 'consolidated.md'),
  leadGen: path.join(WORKSPACE, 'Lead_Gen_Outreach_July2026.md'),
  outreachAgentEmailQueue: path.join(WORKSPACE, 'outreach-agent', 'Queue_Email.json'),
  outreachAgentLinkedinQueue: path.join(WORKSPACE, 'outreach-agent', 'Queue_LinkedIn.json'),
  outreachAgentTelemetry: path.join(WORKSPACE, 'outreach-agent', 'telemetry.json'),
  outreachEventsJsonl: path.join(WORKSPACE, 'outreach-agent', 'outreach_events.jsonl'),
  activityLocalStore: path.join(APP_ROOT, 'data', 'kv-store.json'),
  referralTree: path.join(WORKSPACE, 'Reference Basis', 'referral-tree.png'),
  referralContacts: path.join(APP_ROOT, 'public', 'referral-contacts.json'),
  atsReport: path.join(WORKSPACE, 'ATS_Intelligence_Report.md'),
  cvReport: path.join(WORKSPACE, 'Latest_CV_ATS_Readability_Report.md'),
  myProfile: path.join(WORKSPACE, 'My_Profile.md'),
  output: path.join(APP_ROOT, 'public', 'workspace-snapshot.json'),
  referralTreePublic: path.join(APP_ROOT, 'public', 'referral-tree.png'),
  hiringResources: path.join(APP_ROOT, 'data', 'hiring-resources.json'),
};

const EXTRA_PLATFORMS = [
  { tier: 'P1', name: 'Monster', base_url: 'https://www.monsterindia.com' },
  { tier: 'P2', name: 'Sprout', base_url: 'https://sprout.ai', note: 'Placeholder — confirm exact portal URL' },
  { tier: 'P2', name: 'Hirist', base_url: 'https://www.hirist.com' },
  { tier: 'P2', name: 'Unstop', base_url: 'https://unstop.com' },
  { tier: 'P3', name: 'AmbitionBox', base_url: 'https://www.ambitionbox.com' },
  { tier: 'P1', name: 'Google Careers', base_url: 'https://careers.google.com' },
];

function workspaceUrl(rel) {
  const clean = (rel || '').replace(/^(\.\.\/)+/, '').replace(/^\//, '');
  if (!clean) return '/workspace/';
  return `/workspace/${clean.split('/').map(encodeURIComponent).join('/')}`;
}

function readJson(p) {
  try {
    return JSON.parse(fs.readFileSync(p, 'utf8'));
  } catch {
    return null;
  }
}

function readText(p) {
  try {
    return fs.readFileSync(p, 'utf8');
  } catch {
    return '';
  }
}

function listDirs(dir) {
  try {
    return fs.readdirSync(dir, { withFileTypes: true })
      .filter((d) => d.isDirectory())
      .map((d) => d.name);
  } catch {
    return [];
  }
}

function parseFolderSlug(slug) {
  const idx = slug.indexOf('__');
  if (idx === -1) return { company: slug, role: '' };
  return {
    company: slug.slice(0, idx).replace(/_/g, ' '),
    role: slug.slice(idx + 2).replace(/_/g, ' '),
  };
}

function walkApplications(dir, type) {
  const folders = listDirs(dir);
  const dbJobs = readJson(PATHS.dbSnapshot)?.jobs ?? [];
  const bySlug = Object.fromEntries(dbJobs.map((j) => [j.folder_slug, j]));

  return folders.map((folder) => {
    const metaPath = path.join(dir, folder, 'job_meta.json');
    const meta = readJson(metaPath);
    const parsed = parseFolderSlug(folder);
    const dbMatch = bySlug[folder];

    return {
      folder,
      company: meta?.company ?? dbMatch?.company ?? parsed.company,
      role: meta?.role ?? dbMatch?.role ?? parsed.role,
      status: meta?.scrape_status ?? dbMatch?.live_status ?? 'packet_ready',
      path: path.relative(WORKSPACE, path.join(dir, folder)).replace(/\\/g, '/'),
      url: meta?.url ?? dbMatch?.apply_url ?? '',
      lastUpdated: meta?.last_updated ?? meta?.scraped_at ?? dbMatch?.live_checked_at ?? '',
      isTopPick: dbMatch?.is_top_pick ?? false,
      source: type,
      platform: meta?.platform ?? 'career_page',
      location: meta?.location ?? dbMatch?.region ?? '',
      salary: meta?.salary ?? dbMatch?.salary_display ?? '',
    };
  });
}

function countOutreachStatuses(queue) {
  const counts = {};
  for (const row of queue) {
    const s = row.outreach_status || 'UNKNOWN';
    counts[s] = (counts[s] || 0) + 1;
  }
  return counts;
}

function parseCsvLine(line) {
  const result = [];
  let cur = '';
  let inQ = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (c === '"') {
      inQ = !inQ;
    } else if (c === ',' && !inQ) {
      result.push(cur);
      cur = '';
    } else {
      cur += c;
    }
  }
  result.push(cur);
  return result;
}

function parseHrContactsCsv(text) {
  const lines = text.trim().split(/\r?\n/);
  if (lines.length < 2) return [];
  const headers = parseCsvLine(lines[0]);
  return lines.slice(1).map((line) => {
    const vals = parseCsvLine(line);
    const row = {};
    headers.forEach((h, i) => { row[h.trim()] = (vals[i] ?? '').trim(); });
    return row;
  });
}

function parseCertifications(md) {
  const certs = [];
  for (const line of md.split(/\r?\n/)) {
    const cols = line.split('|').map((c) => c.trim()).filter((c) => c.length > 0);
    if (cols.length >= 3 && /^\d+$/.test(cols[0])) {
      certs.push({
        order: parseInt(cols[0], 10),
        name: cols[1],
        provider: cols[2],
        status: cols[0] === '1' ? 'in_progress' : 'queued',
      });
    }
  }
  return certs;
}

function parseTechParks(md) {
  const companies = [];
  const priorityMatches = md.matchAll(/\*\*Priority ([A-D]):\*\* ([^\n]+)/g);
  const priorities = [...priorityMatches].map((m) => ({ band: m[1], label: m[2] }));

  const companyBlocks = md.matchAll(/### ([^\n]+)\n([\s\S]*?)(?=\n### |\n---|\n## |$)/g);
  for (const m of companyBlocks) {
    const title = m[1].trim();
    if (title.includes('Referral tree') || title.includes('Profile')) continue;
    if (title.startsWith('Tier') || title.includes('Well-Connected')) continue;
    companies.push({ name: title, excerpt: m[2].slice(0, 200).replace(/\n/g, ' ').trim() });
  }

  const namedContacts = ['Anirudh', 'Balaji', 'Dasappa', 'Shiva Ramakrishna', 'Broadridge', 'HCL', 'Mphasis', 'TCS', 'Accenture'];
  const found = namedContacts.filter((n) => md.includes(n));

  return {
    companies: companies.slice(0, 20),
    priorities,
    namedNetwork: found,
    priorityA: priorities.filter((p) => p.band === 'A').length,
  };
}

function parseConsultingTargets(md) {
  const companies = [...md.matchAll(/\*\*Companies covered:\*\* ([^\n]+)/g)];
  const count = companies[0]?.[1]?.match(/\d+/)?.[0] ?? '15';
  const tiers = [...md.matchAll(/## (Tier \d+[^\n]*)/g)].map((m) => m[1]);
  return { companyCount: parseInt(count, 10), tiers, file: 'Lead_Gen_Outreach_July2026.md' };
}

function countQuestions(md) {
  const mcqs = (md.match(/\*\*Q\d+\.\*\*/g) ?? []).length;
  return { questionsTotal: mcqs, sections: (md.match(/^# SECTION/gm) ?? []).length };
}

function mergePlatforms(catalog, hiringResources) {
  const existing = catalog?.portals ?? [];
  const names = new Set(existing.map((p) => p.name.toLowerCase()));
  const merged = [...existing];
  for (const p of EXTRA_PLATFORMS) {
    if (!names.has(p.name.toLowerCase())) merged.push(p);
  }
  for (const p of hiringResources?.remoteAndJobPlatforms ?? []) {
    const key = p.name.toLowerCase();
    if (!names.has(key)) {
      names.add(key);
      merged.push({
        tier: p.tier ?? 'P3',
        name: p.name,
        base_url: p.url,
        note: p.note ?? p.category ?? '',
        scrape_tool: 'manual',
      });
    }
  }
  return merged.sort((a, b) => (a.tier || '').localeCompare(b.tier || ''));
}

function buildPortalStats(platforms, portalApps) {
  return platforms.map((p) => ({
    platform: p.name,
    tier: p.tier,
    baseUrl: p.base_url,
    note: p.note ?? '',
    applicationCount: 0,
    applications: [],
    profileSetup: `Search: ${p.search_template ?? 'manual browse'}`.replace('{query}', 'AI GTM Bangalore'),
  }));
}

function readJsonlTail(filePath, max = 80) {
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

function buildActivityFeed(dbSnapshot, outreachTelemetry, generatedAt) {
  const events = [];
  events.push({
    at: generatedAt,
    agent: 'snapshot',
    channel: 'snapshot',
    vertical: 'overview',
    status: 'completed',
    message: `Workspace snapshot built — ${dbSnapshot?.jobs?.length ?? 0} jobs in db_snapshot`,
  });

  if (outreachTelemetry?.generatedAt) {
    events.push({
      at: outreachTelemetry.generatedAt,
      agent: 'outreach-agent',
      channel: 'outreach',
      vertical: 'linkedin',
      status: 'completed',
      message: `Outreach telemetry: ${outreachTelemetry.totals?.queued ?? 0} queued, ${outreachTelemetry.totals?.sent ?? 0} sent`,
    });
  }

  for (const run of (dbSnapshot?.apply_runs ?? []).slice(-20).reverse()) {
    events.push({
      at: run.ran_at ?? generatedAt,
      agent: 'apply-bot',
      channel: 'career_page',
      vertical: 'career',
      status: run.status === 'needs_human' ? 'needs_human' : 'completed',
      message: `Job #${run.job_id}: ${run.status}${run.message ? ` — ${run.message}` : ''}`,
    });
  }

  const jsonl = readJsonlTail(PATHS.outreachEventsJsonl, 40);
  for (const e of jsonl) {
    events.push({
      at: e.at,
      agent: 'outreach-agent',
      channel: (e.channel ?? 'outreach').toLowerCase(),
      vertical: e.channel === 'EMAIL' ? 'email' : 'linkedin',
      status: String(e.type ?? '').includes('QUEUED') ? 'queued' : 'completed',
      message: `${e.type}: ${e.contact ?? ''} @ ${e.company ?? ''}`,
    });
  }

  try {
    const store = readJson(PATHS.activityLocalStore);
    const local = store?.['activity:events'] ?? [];
    for (const e of local.slice(0, 30)) events.push(e);
  } catch { /* ignore */ }

  return events
    .sort((a, b) => new Date(b.at) - new Date(a.at))
    .slice(0, 150);
}

function main() {
  const careerPages = walkApplications(PATHS.careerPages, 'career_page');
  const portalApps = walkApplications(PATHS.portalApps, 'portal');
  const dbSnapshot = readJson(PATHS.dbSnapshot);
  const catalog = readJson(PATHS.portalsCatalog);
  const hiringResources = readJson(PATHS.hiringResources) ?? {};
  const platforms = mergePlatforms(catalog, hiringResources);
  const portalStats = buildPortalStats(platforms, portalApps);

  portalStats.forEach((ps) => {
    ps.applicationCount = portalApps.length;
    ps.applications = portalApps.slice(0, 5).map((a) => ({
      company: a.company,
      role: a.role,
      status: a.status,
      path: a.path,
    }));
  });

  const outreachQueue = readJson(PATHS.outreachQueue) ?? [];
  const outreachState = readJson(PATHS.outreachState) ?? {};
  const outreachCounts = countOutreachStatuses(outreachQueue);
  const sentEmails = Object.values(outreachState).filter((v) => v.outreach_status === 'SENT').length;
  const immediateSendProgress = readJson(PATHS.immediateSendProgress) ?? {};
  const deliveryRecovery = readJson(PATHS.deliveryRecovery) ?? {};
  const followup24h = readJson(PATHS.followup24h) ?? {};
  const hrContacts = parseHrContactsCsv(readText(PATHS.hrContacts));

  const needsHuman = readJson(PATHS.needsHuman) ?? [];
  const referrals = readJson(PATHS.referralContacts) ?? { contacts: [] };
  const primaryRefs = referrals.contacts?.filter((c) => (c.tier ?? (c.status === 'active' ? 'primary' : 'secondary')) === 'primary').length ?? 0;
  const secondaryRefs = referrals.contacts?.filter((c) => (c.tier ?? (c.status === 'active' ? 'primary' : 'secondary')) === 'secondary').length ?? 0;
  const totalRefs = referrals.contacts?.length ?? 0;

  const certMd = readText(PATHS.certDashboard);
  const certifications = parseCertifications(certMd);
  const questionBank = readText(PATHS.questionBank);
  const interviewPrep = countQuestions(questionBank);
  const techParks = parseTechParks(readText(PATHS.consolidated));
  const consulting = parseConsultingTargets(readText(PATHS.leadGen));
  const outreachAgentEmailQueue = readJson(PATHS.outreachAgentEmailQueue) ?? [];
  const outreachAgentLinkedinQueue = readJson(PATHS.outreachAgentLinkedinQueue) ?? [];
  const outreachAgentTelemetry = readJson(PATHS.outreachAgentTelemetry) ?? {};

  if (fs.existsSync(PATHS.referralTree)) {
    fs.copyFileSync(PATHS.referralTree, PATHS.referralTreePublic);
  }

  const generatedAt = new Date().toISOString();
  const activityFeed = buildActivityFeed(dbSnapshot, outreachAgentTelemetry, generatedAt);

  const snapshot = {
    generatedAt,
    workspaceRoot: WORKSPACE.replace(/\\/g, '/'),
    overview: {
      totalApplications: careerPages.length + portalApps.length,
      careerPages: careerPages.length,
      portals: portalApps.length,
      dbSnapshotJobs: dbSnapshot?.jobs?.length ?? 0,
      dbSyncedAt: dbSnapshot?.synced_at ?? '',
      outreachQueueTotal: outreachQueue.length,
      outreachSent: outreachCounts.SENT ?? sentEmails,
      outreachPending: (outreachCounts.QUEUED ?? 0) + (outreachCounts.READY_FOR_NEXT_WEEK ?? 0),
      outreachReplied: outreachCounts.REPLIED ?? 0,
      hrContactsTotal: hrContacts.length,
      referencesActive: primaryRefs,
      referencesPending: secondaryRefs,
      referencesPrimary: primaryRefs,
      referencesSecondary: secondaryRefs,
      referencesTotal: totalRefs,
      certsTotal: certifications.length,
      certsInProgress: certifications.filter((c) => c.status === 'in_progress').length,
      blockedApplyBot: needsHuman.length,
      interviewQuestions: interviewPrep.questionsTotal,
      techParkCompanies: techParks.companies.length,
    },
    links: {
      nextjsDashboard: workspaceUrl('applications/APPLICATIONS_INDEX.md'),
      nextjsDashboardLocal: 'http://localhost:3000',
      coldEmailDashboard: '/cold-email/',
      jobLeadsHtml: workspaceUrl('job-leads-june2026.html'),
      applicationsIndex: workspaceUrl('applications/APPLICATIONS_INDEX.md'),
      getHiredOverview: workspaceUrl('docs/GET_HIRED_OVERVIEW.md'),
      applyBot: workspaceUrl('apply-bot/packets/index.html'),
      consolidated: workspaceUrl('consolidated.md'),
      certificationDashboard: workspaceUrl('courses and certifications/Certification_Master_Dashboard.md'),
      questionBank: workspaceUrl('question bank interview prep/AI_GTM_Growth_Operator_Question_Bank.md'),
      leadGenOutreach: workspaceUrl('Lead_Gen_Outreach_July2026.md'),
      myProfile: workspaceUrl('My_Profile.md'),
      learningsDoc: workspaceUrl('Learnings- to get hired/Learning Documentation to Get Hired.md'),
      outreachQueue: workspaceUrl('cold DM mailing/outreach_queue.json'),
      hrContacts: workspaceUrl('cold DM mailing/HR_Contact_List.enriched.csv'),
      linkedinQueue: workspaceUrl('outreach-agent/Queue_LinkedIn.json'),
    },
    careerPages,
    portals: portalStats,
    portalApplications: portalApps,
    hiringResources: {
      remoteAndJobPlatforms: hiringResources.remoteAndJobPlatforms ?? [],
      atsResumeBuilders: hiringResources.atsResumeBuilders ?? [],
      interviewPrepSites: hiringResources.interviewPrepSites ?? [],
      freeEducation: hiringResources.freeEducation ?? [],
    },
    needsHuman: needsHuman.map((j) => ({
      jobId: j.job_id,
      company: j.company,
      role: j.role,
      blocker: j.blocker,
      nextAction: j.next_action,
      url: j.latest_listing_url ?? j.apply_url,
    })),
    linkedinDMs: {
      liveQueue: outreachAgentLinkedinQueue,
      telemetry: outreachAgentTelemetry.linkedin ?? {},
      rules: outreachAgentTelemetry.rules ?? {},
      hrContactsSample: hrContacts.slice(0, 50).map((c) => ({
        name: c.name,
        company: c.company,
        title: c.title,
        email: c.email,
        status: c.outreach_status,
        matchScore: c.match_score,
      })),
      hrContactsTotal: hrContacts.length,
      queued: outreachCounts.QUEUED ?? 0,
      readyForNextWeek: outreachCounts.READY_FOR_NEXT_WEEK ?? 0,
      templates: {
        connectionNote:
          'Hi [Name] — [profile-specific hook]. 2026 AI/ML grad seeking a referral for [Role 1] or [Role 2] at [Company]. Worth connecting?',
        initialDm:
          'Thanks for connecting, [Name]. I’m graduating 2026 (B.Tech AI/ML) and hoping for a referral into [specific role(s)] at [Company]. Proof of work: Rs.40K test → 150+ leads, Rs.2.75Cr pipeline, 54% CPL cut. Could you refer me or point me to the right recruiter?',
        followUpDM:
          'Hi [Name] — quick follow-up. Happy to share a one-page on the Rs.40K → Rs.2.75Cr experiment if useful for a [Company] referral. Worth sending over?',
      },
      linkedInProfile: 'https://www.linkedin.com/in/v-s-kavshik',
    },
    coldEmail: {
      routedEmailQueue: outreachAgentEmailQueue,
      sent: outreachCounts.SENT ?? sentEmails,
      pending: (outreachCounts.QUEUED ?? 0) + (outreachCounts.READY_FOR_NEXT_WEEK ?? 0),
      skipped: outreachCounts.SKIPPED_STALE_DOMAIN ?? 0,
      statusBreakdown: outreachCounts,
      immediate: {
        attempted: immediateSendProgress.attempted ?? 0,
        sentUnbounced:
          (followup24h.status_counts?.WAITING_24H ?? 0) +
          (followup24h.status_counts?.SUPPRESSED_REPLY ?? 0) +
          (followup24h.status_counts?.SUPPRESSED_DUPLICATE_SEND ?? 0) +
          (followup24h.status_counts?.SUPPRESSED_FOLLOWUP_ALREADY_SENT ?? 0) +
          (followup24h.status_counts?.ELIGIBLE ?? 0),
        bounced: followup24h.status_counts?.SUPPRESSED_BOUNCE ?? immediateSendProgress.bounced ?? 0,
        fileUploadThrottled: immediateSendProgress.failed ?? 0,
        duplicateExtraMessages: 15,
      },
      recovery: {
        uniqueBounces: deliveryRecovery.unique_bounces ?? 0,
        companiesAffected: deliveryRecovery.companies_affected ?? 0,
        authenticatedAlternatives: deliveryRecovery.authenticated_alternatives_shortlisted ?? 0,
        alternativesRequired: deliveryRecovery.alternatives_required_total ?? 0,
        remainingGap: deliveryRecovery.remaining_authentication_gap ?? 0,
      },
      followup24h: {
        eligible: followup24h.eligible ?? 0,
        waiting: followup24h.status_counts?.WAITING_24H ?? 0,
        suppressedBounce: followup24h.status_counts?.SUPPRESSED_BOUNCE ?? 0,
        suppressedReply: followup24h.status_counts?.SUPPRESSED_REPLY ?? 0,
        suppressedDuplicate: followup24h.status_counts?.SUPPRESSED_DUPLICATE_SEND ?? 0,
        rule: followup24h.rule ?? '',
      },
      dashboardUrl: '/cold-email/',
      batches: ['outreach_batch_immediate_2026-07-25'],
      topSubjects: [
        'Internship Inquiry — AI GTM & Growth Operator',
        'Bangalore-based AI GTM operator — quick intro',
        'Performance marketing + LLM workflows — open to chat?',
      ],
    },
    references: {
      active: primaryRefs,
      pending: secondaryRefs,
      primary: primaryRefs,
      secondary: secondaryRefs,
      total: totalRefs,
      contacts: referrals.contacts ?? [],
      whatsapp: referrals.whatsapp ?? {},
      methodology: referrals.methodology ?? {},
      referralTreeImage: '/referral-tree.png',
      sriramNetwork: ['Broadridge', 'HCL', 'Mphasis', 'TCS', 'Accenture', 'SEZ Officers'],
    },
    learning: {
      certifications,
      hiringResources: {
        atsResumeBuilders: hiringResources.atsResumeBuilders ?? [],
        freeEducation: hiringResources.freeEducation ?? [],
      },
      cvOptimization: [
        { item: 'ATS-polished CV (canonical)', file: 'Printable Latest VSaiKavshik_ATS_Polished_CV.pdf', status: 'done' },
        { item: 'My_Profile.md — source of truth', file: '../My_Profile.md', status: 'done' },
        { item: 'ATS Intelligence Report', file: '../ATS_Intelligence_Report.md', status: 'review' },
        { item: 'CV Readability Report', file: '../Latest_CV_ATS_Readability_Report.md', status: 'review' },
      ],
      social: {
        instagram: { status: 'placeholder', note: 'Add handle and content strategy' },
        discord: { status: 'placeholder', note: 'Add communities list (GTM, AI, Bangalore jobs)' },
      },
      skillUpgradation: certifications.slice(0, 6).map((c) => c.name),
    },
    interviewPrep: {
      ...interviewPrep,
      targetScore: '50/50',
      passThreshold: '35/50',
      studyPlanDays: 14,
      file: '../question bank interview prep/AI_GTM_Growth_Operator_Question_Bank.md',
      sites: hiringResources.interviewPrepSites ?? [],
    },
    techParks,
    consulting,
    futureChannels: [
      { name: 'Recruiter agencies', status: 'planned', note: 'Top Bangalore agencies TBD' },
      { name: 'Campus / alumni networks', status: 'active', note: 'Tied to References vertical' },
      { name: 'Hackathons / Unstop', status: 'planned', note: 'Visibility + learning' },
      { name: 'Twitter/X personal brand', status: 'future', note: 'Optional channel' },
      { name: 'Portfolio / case studies', status: 'active', note: 'QD Prints + QD & Co GTM work' },
    ],
    activityFeed,
  };

  fs.writeFileSync(PATHS.output, JSON.stringify(snapshot, null, 2), 'utf8');
  console.log(`Snapshot written: ${PATHS.output}`);
  console.log(`  Career pages: ${careerPages.length}`);
  console.log(`  Portal apps: ${portalApps.length}`);
  console.log(`  Outreach queue: ${outreachQueue.length}`);
  console.log(`  HR contacts: ${hrContacts.length}`);
  console.log(`  Certifications: ${certifications.length}`);
}

main();
