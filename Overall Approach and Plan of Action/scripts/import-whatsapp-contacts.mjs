#!/usr/bin/env node
/**
 * Imports the WhatsApp "IMPORTANT CONTACTS" export into referral-contacts.json.
 *
 * The source archive is extracted once into imports/whatsapp-chat. This script
 * parses every embedded vCard (including multi-contact .vcf files), associates
 * nearby chat notes, deduplicates contacts, and applies a conservative
 * job-search relevance classification.
 */
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const APP_ROOT = path.resolve(__dirname, '..');
const IMPORT_DIR = path.join(APP_ROOT, 'imports', 'whatsapp-chat');
const OUTPUT = path.join(APP_ROOT, 'public', 'referral-contacts.json');
const CHAT_FILE = path.join(IMPORT_DIR, 'WhatsApp Chat with IMPORTANT CONTACTS.txt');

const CHAT_ONLY_CONTACTS = [
  {
    name: 'Sai Visu Mama',
    relationship: 'Family referral; number to collect from Nana',
    tier: 'primary',
    lastTouch: '2024-09-27',
    notes: 'Chat reminder: take Sai Visu Mama’s number from Nana.',
  },
  {
    name: 'ISB PGPYL Admissions',
    relationship: 'Education / admissions contact',
    tier: 'secondary',
    phones: ['918790657258', '7207660322'],
    emails: ['pgpyl@isb.edu'],
    lastTouch: '2025-11-06',
    notes: 'ISB PGPYL admissions contact details and application link saved in the chat.',
  },
  {
    name: 'Syed Quiser Ahmed',
    relationship: 'Infosys leadership contact via Zafar Sir’s club',
    tier: 'primary',
    emails: ['Syed_ahmed12@infosys.com'],
    urls: ['https://www.linkedin.com/in/syedquiserahmed'],
    lastTouch: '2025-11-06',
    notes: 'Identified in the chat as an Infosys head who attended a responsible-AI event.',
  },
  {
    name: 'Mega Digital Flex & Vinyl Printing',
    relationship: 'Printing vendor',
    tier: 'secondary',
    phones: ['9003224800'],
    lastTouch: '2025-11-06',
    notes: 'Digital flex and vinyl printing vendor.',
  },
  {
    name: 'Usha Digital Printing',
    relationship: 'Printing vendor',
    tier: 'secondary',
    phones: ['9036080468'],
    lastTouch: '2025-11-06',
    notes: 'Digital printing contact in Sultanpete.',
  },
  {
    name: 'Ramesh — Huppme',
    relationship: 'E-commerce / apparel business contact',
    tier: 'secondary',
    emails: ['ramesh@huppme.com'],
    lastTouch: '2025-11-06',
    notes: 'Chat note suggests approaching Huppme for its Hogwarts T-shirt page.',
  },
  {
    name: 'Sai Vidya Institute Principal',
    relationship: 'Academic leadership contact',
    tier: 'secondary',
    emails: ['principal@saividya.ac.in'],
    lastTouch: '2025-11-06',
    notes: 'Principal’s email saved in the important-contacts chat.',
  },
  {
    name: 'Leaf 2 Plate',
    relationship: 'Areca-leaf tableware manufacturer',
    tier: 'secondary',
    phones: ['9113839557'],
    lastTouch: '2025-11-06',
    notes: 'Areca and sal-leaf disposable plates supplier.',
  },
  {
    name: 'VC Eco Products',
    relationship: 'Areca and paper tableware manufacturer',
    tier: 'secondary',
    phones: ['9148926895'],
    lastTouch: '2025-11-06',
    notes: 'Areca and paper plates/cups manufacturer.',
  },
  {
    name: 'Areca Distributors Cottonpete',
    relationship: 'Tableware distributor',
    tier: 'secondary',
    phones: ['8951257907'],
    lastTouch: '2025-11-06',
    notes: 'Areca-products distributor in Cottonpete.',
  },
  {
    name: 'Sunil Sethi',
    relationship: 'Former boss / corporate connection',
    tier: 'primary',
    urls: ['https://www.linkedin.com/in/sunil-sethi-70424b1'],
    lastTouch: '2025-11-06',
    notes: 'Saved as a highly regarded former boss and a potentially valuable corporate connection.',
  },
  {
    name: 'Faux Leather Jackets Supplier',
    relationship: 'Apparel supplier',
    tier: 'secondary',
    phones: ['9999502096'],
    lastTouch: '2025-11-06',
    notes: 'Faux-leather jackets supplier.',
  },
  {
    name: 'Srinivas — Leather Jackets',
    relationship: 'Apparel supplier',
    tier: 'secondary',
    phones: ['9894782028'],
    lastTouch: '2025-11-06',
    notes: 'Original-leather jackets supplier.',
  },
  {
    name: 'Prakash Sir — Vasavi Files & Folders',
    relationship: 'Paper and packaging supplier',
    tier: 'secondary',
    phones: ['9341211116'],
    lastTouch: '2025-11-06',
    notes: 'Cottonpete supplier for paper, packaging, and custom cutting.',
  },
  {
    name: 'Anikesh — Vibgyor High Yelahanka',
    relationship: 'School contact',
    tier: 'secondary',
    phones: ['8777089880'],
    lastTouch: '2026-01-08',
    notes: 'Vibgyor High, Yelahanka contact.',
  },
  {
    name: 'Silverline Electronics',
    relationship: 'Electronics business contact',
    tier: 'secondary',
    emails: ['silverlineelectro2015@gmail.com'],
    lastTouch: '2026-01-21',
    notes: 'Business email saved directly in the chat.',
  },
  {
    name: 'Arsanal',
    relationship: 'Performance-marketing peer',
    tier: 'secondary',
    phones: ['918095530655'],
    lastTouch: '2026-05-10',
    notes: 'Looking for performance-marketing internships and projects.',
  },
  {
    name: 'Vivek — SEO / GEO / AEO',
    relationship: 'Search-marketing specialist',
    tier: 'secondary',
    phones: ['7974437308'],
    lastTouch: '2026-05-10',
    notes: 'SEO, GEO, and AEO practitioner.',
  },
  {
    name: 'Nidhish',
    relationship: 'Multi-domain marketing specialist',
    tier: 'secondary',
    phones: ['8903721904'],
    lastTouch: '2026-05-10',
    notes: 'Works across multiple marketing domains.',
  },
  {
    name: 'Prem — Performance Marketing',
    relationship: 'Performance-marketing specialist',
    tier: 'secondary',
    phones: ['9743368403'],
    lastTouch: '2026-05-10',
    notes: 'Chat notes 2–3 years of performance-marketing experience.',
  },
  {
    name: 'Kalai',
    relationship: 'SEO / AEO / GEO platform contact',
    tier: 'secondary',
    phones: ['9787377348'],
    lastTouch: '2026-05-10',
    notes: 'Runs or works with a platform in SEO, AEO, and GEO.',
  },
  {
    name: 'Prachi — Performance Marketer',
    relationship: 'Performance-marketing specialist',
    tier: 'secondary',
    phones: ['9131558984'],
    lastTouch: '2026-05-10',
    notes: 'Performance marketer saved directly in the chat.',
  },
  {
    name: 'Dinakar Uncle',
    relationship: 'Family / personal network',
    tier: 'primary',
    phones: ['447448596660'],
    lastTouch: '2026-07-19',
    notes: 'Recent family-network contact saved directly in the chat.',
  },
  {
    name: 'Raja Ram Uncle',
    relationship: 'Shri Ram uncle’s cousin; Nana contact',
    tier: 'primary',
    phones: ['919600874477'],
    lastTouch: '2026-07-20',
    notes: 'Explicitly offered to refer the CV within Oracle and also to Google and Amazon.',
  },
];

const POSITIVE_STRONG = [
  'can get job', 'help in getting a job', 'job reference', 'internship reference',
  'refer your cv', 'role opportunities', 'corporate connects', 'well connected',
  'hr ', ' hr', 'human resources', 'recruiter', 'talent acquisition',
];
const POSITIVE_ROLE = [
  'infosys', 'ibm', 'capgemini', 'nokia', 'voya', 'target', 'bosch', 'volvo',
  'jio', 'software', 'saas', 'it ref', 'data science', 'research paper',
  'professor', 'principal', 'alumni', 'manager', 'head', 'director', 'hod',
  'ceo', 'owner', 'performance marketing', 'digital marketing', 'agency owner',
  'real estate connections',
];
const WARM_LINK = [
  'uncle', 'mama', 'akka', 'anna', ' ref', 'reference', 'nana', 'amma',
  'former boss', 'ex boss',
];
const VENDOR_HEAVY = [
  'vendor', 'supplier', 'printing', 'printer', 'tshirt', 't shirt', 'garment',
  'apparel', 'fabric', 'yarn', 'wedding card', 'sticker', 'packaging',
  'transport', 'courier', 'waterbottle', 'table ware', 'tableware', 'areca',
  'lamination', 'banner', 'badges', 'stockist', 'manufacturing', 'scissors',
  'leather jacket',
];

function normalizePhone(value) {
  const digits = String(value ?? '').replace(/\D/g, '');
  return digits.length >= 8 ? digits : '';
}

function normalizeName(value) {
  return String(value ?? '')
    .normalize('NFKD')
    .replace(/[^\p{L}\p{N}]+/gu, ' ')
    .trim()
    .toLowerCase();
}

function slugify(value) {
  return normalizeName(value).replace(/\s+/g, '-').slice(0, 70) || 'unnamed-contact';
}

function cleanValue(value) {
  return String(value ?? '')
    .replace(/\\n/gi, ' ')
    .replace(/\\([,;\\])/g, '$1')
    .replace(/\s+/g, ' ')
    .trim();
}

function firstProperty(block, property) {
  const match = block.match(new RegExp(`(?:^|\\r?\\n)(?:item\\d+\\.)?${property}(?:;[^:]*)?:(.*)`, 'i'));
  return cleanValue(match?.[1] ?? '');
}

function allProperties(block, property) {
  const values = [];
  const regex = new RegExp(`(?:^|\\r?\\n)(?:item\\d+\\.)?${property}(?:;[^:]*)?:(.*)`, 'gi');
  for (const match of block.matchAll(regex)) values.push(cleanValue(match[1]));
  return values.filter(Boolean);
}

function parseChatMessages(text) {
  const messages = [];
  const start = /^(\d{2}\/\d{2}\/\d{4}),\s.+?\s-\s([^:]+):\s?(.*)$/;
  for (const line of text.split(/\r?\n/)) {
    const match = line.match(start);
    if (match) {
      const [day, month, year] = match[1].split('/');
      messages.push({
        date: `${year}-${month}-${day}`,
        author: match[2],
        text: match[3],
      });
    } else if (messages.length) {
      messages.at(-1).text += `\n${line}`;
    }
  }
  return messages;
}

function attachmentContexts(messages) {
  const result = new Map();
  for (let index = 0; index < messages.length; index += 1) {
    const match = messages[index].text.match(/^(.+?\.vcf) \(file attached\)/i);
    if (!match) continue;
    const file = match[1];
    const notes = [];
    for (let offset = 1; offset <= 5 && index + offset < messages.length; offset += 1) {
      const next = messages[index + offset];
      if (/\(file attached\)/i.test(next.text)) break;
      if (next.date !== messages[index].date) break;
      const cleaned = next.text.replace(/<This message was edited>/gi, '').trim();
      if (cleaned && !/^<Media omitted>$/i.test(cleaned)) notes.push(cleaned);
    }
    const entry = { date: messages[index].date, notes: notes.join(' · ') };
    const prior = result.get(file);
    if (!prior || entry.notes.length > prior.notes.length || entry.date > prior.date) result.set(file, entry);
  }
  return result;
}

function inferRelationship(text) {
  const value = text.toLowerCase();
  if (/\bhr\b/.test(value) || value.includes('human resources')) return 'HR / recruiting contact';
  if (value.includes('professor') || value.includes('research') || value.includes('principal') || value.includes('hod')) {
    return 'Academic / faculty network';
  }
  if (value.includes('alumni')) return 'Alumni / professional network';
  if (value.includes('performance marketing') || value.includes('digital marketing') || value.includes('google business profile')) {
    return 'Marketing professional';
  }
  if (value.includes('software') || value.includes('saas') || value.includes('it ref')) return 'Technology professional';
  if (['jio', 'target', 'nokia', 'voya', 'ibm', 'infosys'].some((company) => value.includes(company))) {
    return 'Company / professional network';
  }
  if (WARM_LINK.some((keyword) => value.includes(keyword))) return 'Warm personal / referred contact';
  if (VENDOR_HEAVY.some((keyword) => value.includes(keyword))) return 'Vendor / business network';
  if (value.includes('internship') || value.includes('student') || value.includes(' pu')) return 'University / peer network';
  return 'Important-contact archive';
}

function classify(text) {
  const value = text.toLowerCase();
  const strong = POSITIVE_STRONG.filter((keyword) => value.includes(keyword));
  const role = POSITIVE_ROLE.filter((keyword) => value.includes(keyword));
  const warm = WARM_LINK.filter((keyword) => value.includes(keyword));
  const vendor = VENDOR_HEAVY.filter((keyword) => value.includes(keyword));
  const score = strong.length * 5 + role.length * 2 + warm.length - vendor.length * 3;
  const tier = strong.length > 0 || score >= 3 ? 'primary' : 'secondary';
  let reason = 'Archived important contact; keep in the review pool.';
  if (strong.length) reason = 'Explicit job, internship, referral, HR, or strong-network evidence in the chat.';
  else if (tier === 'primary') reason = 'Relevant professional role plus a warm or high-value connection signal.';
  else if (vendor.length) reason = 'Primarily a vendor, supplier, or operational business contact.';
  return { tier, score, reason };
}

function parseVcardFile(filePath, context) {
  const raw = fs.readFileSync(filePath, 'utf8');
  const blocks = [...raw.matchAll(/BEGIN:VCARD[\s\S]*?END:VCARD/gi)].map((match) => match[0]);
  return blocks.map((block, index) => {
    const fallback = path.basename(filePath, '.vcf');
    const name = firstProperty(block, 'FN') || (blocks.length > 1 ? `${fallback} #${index + 1}` : fallback);
    const phones = allProperties(block, 'TEL').map(normalizePhone).filter(Boolean);
    const emails = allProperties(block, 'EMAIL');
    const urls = allProperties(block, 'URL');
    const org = firstProperty(block, 'ORG').replace(/^null$/i, '');
    const title = firstProperty(block, 'TITLE');
    const identityEvidence = [name, fallback, org, title].filter(Boolean).join(' · ');
    const evidence = [identityEvidence, context?.notes].filter(Boolean).join(' · ');
    const classification = classify(evidence);
    return {
      name,
      relationship: inferRelationship(identityEvidence) === 'Important-contact archive'
        ? inferRelationship(evidence)
        : inferRelationship(identityEvidence),
      tier: classification.tier,
      status: classification.tier === 'primary' ? 'active' : 'pending',
      phones,
      emails,
      urls,
      organization: org,
      title,
      lastTouch: context?.date ?? '',
      nextAction: classification.tier === 'primary'
        ? 'Validate role and request a warm introduction'
        : 'Review and promote to Primary if job-relevant',
      notes: context?.notes ?? '',
      classificationReason: classification.reason,
      classificationScore: classification.score,
      source: 'whatsapp-vcard',
      sourceFiles: [path.basename(filePath)],
    };
  });
}

function mergeUnique(left = [], right = []) {
  return [...new Set([...left, ...right].filter(Boolean))];
}

function chooseKey(contact) {
  const phone = contact.phones?.map(normalizePhone).find(Boolean);
  return phone ? `phone:${phone}` : `name:${normalizeName(contact.name)}`;
}

function contactKeys(contact) {
  const keys = (contact.phones ?? []).map(normalizePhone).filter(Boolean).map((phone) => `phone:${phone}`);
  const normalized = normalizeName(contact.name);
  if (normalized) keys.push(`name:${normalized}`);
  const withoutParenthetical = normalizeName(String(contact.name ?? '').replace(/\([^)]*\)/g, ''));
  if (withoutParenthetical && withoutParenthetical !== normalized) keys.push(`name:${withoutParenthetical}`);
  const knownAliases = {
    'raja ram uncle': 'raja-ram-warm-referral',
    'raja ram sri ram mama ref': 'raja-ram-warm-referral',
  };
  if (knownAliases[normalized]) keys.push(`alias:${knownAliases[normalized]}`);
  return [...new Set(keys.length ? keys : [chooseKey(contact)])];
}

function mergeContact(target, incoming) {
  target.phones = mergeUnique(target.phones, incoming.phones);
  target.emails = mergeUnique(target.emails, incoming.emails);
  target.urls = mergeUnique(target.urls, incoming.urls);
  target.sourceFiles = mergeUnique(target.sourceFiles, incoming.sourceFiles);
  if (!target.organization && incoming.organization) target.organization = incoming.organization;
  if (!target.title && incoming.title) target.title = incoming.title;
  if ((!target.notes || incoming.notes?.length > target.notes.length) && incoming.notes) target.notes = incoming.notes;
  if ((!target.relationship || target.relationship === 'Important-contact archive') && incoming.relationship) {
    target.relationship = incoming.relationship;
  }
  if (incoming.lastTouch > (target.lastTouch ?? '')) target.lastTouch = incoming.lastTouch;
  if (incoming.tier === 'primary') {
    target.tier = 'primary';
    target.status = 'active';
    target.nextAction = incoming.nextAction;
    target.classificationReason = incoming.classificationReason;
  }
  target.classificationScore = Math.max(target.classificationScore ?? 0, incoming.classificationScore ?? 0);
  if (target.source !== incoming.source) target.source = 'merged';
}

function main() {
  const chat = fs.existsSync(CHAT_FILE) ? fs.readFileSync(CHAT_FILE, 'utf8') : '';
  const messages = parseChatMessages(chat);
  const contexts = attachmentContexts(messages);
  const vcfFiles = fs.readdirSync(IMPORT_DIR)
    .filter((file) => file.toLowerCase().endsWith('.vcf'))
    .sort((a, b) => a.localeCompare(b));

  const existing = fs.existsSync(OUTPUT) ? JSON.parse(fs.readFileSync(OUTPUT, 'utf8')) : { contacts: [] };
  const manual = (existing.contacts ?? [])
    .filter((contact) => !['whatsapp-vcard', 'whatsapp-chat', 'merged'].includes(contact.source))
    .map((contact) => ({
      ...contact,
      tier: contact.tier ?? (contact.status === 'active' ? 'primary' : 'secondary'),
      source: contact.source ?? 'manual',
      sourceFiles: contact.sourceFiles ?? [],
      phones: contact.phones ?? (contact.phone ? [contact.phone] : []),
      emails: contact.emails ?? [],
      urls: contact.urls ?? [],
      classificationReason: contact.classificationReason ?? 'Existing manually curated dashboard reference.',
    }));

  const parsed = vcfFiles.flatMap((file) => parseVcardFile(path.join(IMPORT_DIR, file), contexts.get(file)));
  const jayTarget = parsed.find((contact) => normalizeName(contact.name) === 'jay target manyata tech park');
  if (jayTarget) jayTarget.phones = mergeUnique(jayTarget.phones, ['917904079303']);
  const chatOnly = CHAT_ONLY_CONTACTS.map((contact) => ({
    status: contact.tier === 'primary' ? 'active' : 'pending',
    phones: contact.phones ?? [],
    emails: contact.emails ?? [],
    urls: contact.urls ?? [],
    organization: '',
    title: '',
    nextAction: contact.tier === 'primary'
      ? 'Validate role and request a warm introduction'
      : 'Review and promote to Primary if job-relevant',
    classificationReason: contact.tier === 'primary'
      ? 'Manually identified in the chat as a warm or job-relevant reference.'
      : 'Chat-only contact retained for later review.',
    classificationScore: contact.tier === 'primary' ? 5 : 0,
    source: 'whatsapp-chat',
    sourceFiles: ['WhatsApp Chat with IMPORTANT CONTACTS.txt'],
    ...contact,
  }));

  const byKey = new Map();
  const uniqueContacts = new Set();
  for (const contact of [...manual, ...parsed, ...chatOnly]) {
    const keys = contactKeys(contact);
    const target = keys.map((key) => byKey.get(key)).find(Boolean);
    if (target) mergeContact(target, contact);
    else uniqueContacts.add(structuredClone(contact));
    const resolved = target ?? [...uniqueContacts].at(-1);
    for (const key of keys) byKey.set(key, resolved);
  }

  const contacts = [...uniqueContacts]
    .map((contact) => {
      const phoneSuffix = contact.phones?.map(normalizePhone).find(Boolean)?.slice(-6);
      return {
      ...contact,
      id: contact.id ?? `${slugify(contact.name)}${phoneSuffix ? `-${phoneSuffix}` : ''}`,
      companiesReached: contact.companiesReached ?? [],
      };
    })
    .sort((a, b) => a.tier.localeCompare(b.tier) || a.name.localeCompare(b.name));

  const primary = contacts.filter((contact) => contact.tier === 'primary').length;
  const secondary = contacts.length - primary;
  const imported = contacts.filter((contact) => contact.source !== 'manual').length;
  const rawCards = parsed.length;

  const output = {
    updatedAt: new Date().toISOString().slice(0, 10),
    methodology: {
      primary: 'Explicit referral/job/internship/HR evidence, or a relevant professional role with a warm/high-value connection signal.',
      secondary: 'Vendor, supplier, peer, or unclear contact retained for review and possible promotion.',
      note: 'This is a conservative first-pass classification. Tier changes made in the dashboard are saved in that browser.',
    },
    contacts,
    outcomes: existing.outcomes ?? [],
    whatsapp: {
      status: 'imported',
      importPath: 'imports/whatsapp-chat/',
      sourceArchive: '../Reference Basis/WhatsApp Chat with IMPORTANT CONTACTS.zip',
      sourceFiles: {
        archiveEntries: 204,
        vcfFiles: vcfFiles.length,
        embeddedVcards: rawCards,
        chatLog: path.basename(CHAT_FILE),
        chatMessages: messages.length,
        images: 8,
        documents: 1,
        nestedArchives: 1,
        nestedArchiveNote: 'Historical export through 2026-06-26; outer archive is the current superset.',
      },
      counts: {
        importedUnique: imported,
        totalReferences: contacts.length,
        primary,
        secondary,
      },
      message: `${rawCards} vCards plus chat-only contacts analyzed; ${contacts.length} deduplicated references available.`,
    },
  };

  fs.writeFileSync(OUTPUT, `${JSON.stringify(output, null, 2)}\n`, 'utf8');
  console.log(`References written: ${OUTPUT}`);
  console.log(`  VCF files: ${vcfFiles.length}`);
  console.log(`  Embedded vCards: ${rawCards}`);
  console.log(`  Deduplicated references: ${contacts.length}`);
  console.log(`  Primary: ${primary}`);
  console.log(`  Secondary: ${secondary}`);
}

main();
