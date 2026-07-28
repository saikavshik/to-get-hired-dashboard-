#!/usr/bin/env node
/**
 * Tailored LinkedIn DM rewrite — referral-focused, profile-specific, char-limited.
 * Run: node scripts/rewrite-linkedin-dms.mjs
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const QUEUE = path.join(__dirname, '..', 'Queue_LinkedIn.json');

function truncate(text, limit) {
  if (text.length <= limit) return text;
  return `${text.slice(0, limit - 1).trimEnd()}…`;
}

/** Hand-crafted drafts keyed by lead id */
const DRAFTS = {
  'linkedin:sumitpremi': {
    connectionNote:
      'Hi Sumit — your Campus Batch 2026 + “Proof of work > CV” post stood out. 2026 AI/ML grad seeking a referral for Analyst roles at Razorpay. Worth connecting?',
    initialDm:
      'Thanks for connecting, Sumit. I’m graduating 2026 (B.Tech AI/ML) and hoping for a referral into Junior Risk Analyst or Business Analyst at Razorpay. Proof of work: Rs.40K test → 150+ leads, Rs.2.75Cr pipeline, 54% CPL cut. Could you refer me or point me to the right campus recruiter?',
    followUpDm:
      'Hi Sumit — one follow-up. Happy to share a one-page on the Rs.40K → Rs.2.75Cr experiment if it helps a Razorpay Analyst referral. Worth sending over?',
  },
  'linkedin:sameer-joshi-951754b4': {
    connectionNote:
      'Hi Sameer — your India TA leadership for Strategy & Consulting stood out. 2026 AI/ML grad seeking referral for AI Associate or Business Analyst at Accenture. Open to connect?',
    initialDm:
      'Thanks, Sameer. I’m a 2026 B.Tech AI/ML grad targeting Accenture’s Bengaluru AI/ML Computational Science Associate role. I’ve run Rs.6L+ monthly ad budgets and cut CPL 54% on a Rs.40K test. Could you refer me or route me to the right hiring team?',
    followUpDm:
      'Hi Sameer — quick follow-up on Accenture AI Associate / Business Analyst. I can share a one-page funnel breakdown behind the 54% CPL cut. Useful for a referral?',
  },
  'linkedin:shivapriya-s-pillai-8b1063140': {
    connectionNote:
      'Hi Shivapriya — your Account Integrity hiring across data, product & risk ops stood out. 2026 AI/ML grad seeking referral for ML Data Operations at Amazon Bengaluru. Worth connecting?',
    initialDm:
      'Thanks, Shivapriya. I’m graduating 2026 (AI/ML) and hoping for a referral into Amazon’s GO-AI ML Data Operations Associate role in Bengaluru. I’ve built LLM workflows and managed data-heavy growth ops at scale (500+ B2B clients). Referral or right recruiter?',
    followUpDm:
      'Hi Shivapriya — follow-up on Amazon ML Data Ops referral. Happy to share how I structured CRM + reporting for 10K+ order ops. Worth a look for the associate role?',
  },
  'linkedin:adhavanxavier': {
    connectionNote:
      'Hi Adhavan — your “purple squirrel” lens on EY GDS tech hiring stood out. 2026 AI/ML grad seeking referral for Analyst or AI Consultant roles. Open to connect?',
    initialDm:
      'Thanks, Adhavan. I’m a 2026 AI/ML grad targeting EY GDS entry-level AI/Data routes (e.g. Frontier AI Layered Defense). Proof: Rs.40K → Rs.2.75Cr pipeline with 54% CPL reduction on paid acquisition. Could you refer me or point me to the right req owner?',
    followUpDm:
      'Hi Adhavan — follow-up on EY GDS Analyst / AI Consultant referral. I can share a one-page on my 12-step experiment loop behind the CPL cut. Useful?',
  },
  'linkedin:jagan-subburam-00848576': {
    connectionNote:
      'Hi Jagan — your campus + niche delivery hiring at Deloitte stood out. 2026 AI/ML grad seeking referral for Change Management Analyst (Bengaluru). Worth connecting?',
    initialDm:
      'Thanks, Jagan. I’m graduating 2026 and hoping for a referral into Deloitte’s Bengaluru Change Management Analyst role (Org Transformation). I combine analytics with GTM execution — Rs.2.75Cr pipeline from a Rs.40K test. Referral or right TA contact?',
    followUpDm:
      'Hi Jagan — follow-up on Deloitte Analyst referral. Happy to share a short case on pipeline build + 54% CPL reduction. Worth sending for the Bengaluru req?',
  },
  'linkedin:shreya-mishra-2b3baa2ba': {
    connectionNote:
      'Hi Shreya — your data-driven TA work building food-tech teams stood out. 2026 AI/ML grad seeking referral for Business Analyst or Growth roles at Zomato. Open to connect?',
    initialDm:
      'Thanks, Shreya. I’m a 2026 AI/ML grad and founder hoping for a Zomato referral into Business Analyst or Performance Marketing roles. Proof: Rs.40K test → 150+ leads, 54% CPL cut, Rs.2.75Cr pipeline in 14 days. Referral or Eternal route?',
    followUpDm:
      'Hi Shreya — follow-up on Zomato referral. I can share the one-page growth experiment behind the CPL cut. Useful for analytics or growth reqs?',
  },
  'linkedin:dhruv-chadha-6562b326': {
    connectionNote:
      'Hi Dhruv — your writing on judgment in AI-era hiring stood out. 2026 AI/ML grad seeking referral for BlackRock India Analyst routes. Worth connecting?',
    initialDm:
      'Thanks, Dhruv. I’m graduating 2026 (AI/ML) and hoping for a referral into BlackRock India’s early-career Analyst path. Strongest proof: structured market analysis + Rs.40K → Rs.2.75Cr pipeline with 54% CPL reduction. Right campus contact or referral?',
    followUpDm:
      'Hi Dhruv — follow-up on BlackRock Analyst referral. Happy to share a one-page market-analysis breakdown. Worth it for the India early-career route?',
  },
  'linkedin:nehamalhotratalentsourcing': {
    connectionNote:
      'Hi Neha — your 67% proactive-hire results at Adobe India GTM stood out. 2026 AI/ML grad seeking referral for Marketing Analyst or Growth roles. Open to connect?',
    initialDm:
      'Thanks, Neha. I’m a 2026 AI/ML grad and growth founder hoping for an Adobe referral into Marketing Insights Analyst or Performance Marketing roles. I cut CPL 54% and built Rs.2.75Cr+ pipeline from a Rs.40K test. Referral or right grad recruiter?',
    followUpDm:
      'Hi Neha — follow-up on Adobe referral. I can share a one-page on the Rs.40K growth experiment. Useful for India grad pipeline roles?',
  },
  'linkedin:meghna-rawat-601924195': {
    connectionNote:
      'Hi Meghna — your campus TA work (150+ early-career technologists) stood out. 2026 AI/ML grad seeking referral for BlackRock India Analyst routes. Worth connecting?',
    initialDm:
      'Thanks, Meghna. I’m graduating 2026 and hoping for a BlackRock India Analyst referral. I bring analytics + GTM proof: Rs.40K test → Rs.2.75Cr pipeline, 54% CPL reduction. Could you refer me or point me to the right campus program?',
    followUpDm:
      'Hi Meghna — follow-up on BlackRock campus referral. Happy to share a short analyst-style case on the pipeline experiment. Worth sending?',
  },
  'linkedin:nandini-shetty-b5023520': {
    connectionNote:
      'Hi Nandini — your Futureforce / entry-level hiring focus at Salesforce stood out. 2026 AI/ML grad seeking referral for Content Marketing Analyst or BA roles. Open to connect?',
    initialDm:
      'Thanks, Nandini. I’m a 2026 AI/ML grad targeting Salesforce Futureforce India — Content Marketing Analyst or Business Analyst. Proof: B2B growth founder, Rs.6L+ monthly ad spend, 54% CPL cut on a Rs.40K test. Referral or right recruiter?',
    followUpDm:
      'Hi Nandini — follow-up on Salesforce referral (Content Marketing Analyst / BA). I can share a one-page funnel + content performance breakdown. Useful?',
  },
  'linkedin:sonalimisra': {
    connectionNote:
      'Hi Sonali — your mentorship + apprenticeship focus at Bain stood out. 2026 AI/ML grad seeking referral for Associate / Business Analyst routes. Worth connecting?',
    initialDm:
      'Thanks, Sonali. I’m graduating 2026 (AI/ML) and hoping for a Bain India referral into Associate Consultant or Business Analyst paths. I combine structured analysis with founder GTM — Rs.2.75Cr pipeline from Rs.40K. Referral or right early-career contact?',
    followUpDm:
      'Hi Sonali — follow-up on Bain referral. Happy to share a concise case study on market analysis + pipeline build. Worth it for early-career consulting?',
  },
  'linkedin:raman-oberoi-41279118': {
    connectionNote:
      'Hi Raman — your national TA leadership as PwC builds AI Edge stood out. 2026 AI/ML grad seeking referral for Associate Tech Consulting or BA. Open to connect?',
    initialDm:
      'Thanks, Raman. I’m a 2026 AI/ML grad hoping for a PwC India referral into Associate — Technology Consulting (Bengaluru, freshers welcome) or Business Analyst. Proof: AI GTM operator — Rs.40K → Rs.2.75Cr pipeline, 54% CPL cut. Referral or campus route?',
    followUpDm:
      'Hi Raman — follow-up on PwC referral. I can share a one-page on AI-assisted GTM + analytics work. Useful for Associate Tech Consulting?',
  },
  'linkedin:pooja--more': {
    connectionNote:
      'Hi Pooja — your consulting + digital strategy hiring scope at KPMG stood out. 2026 AI/ML grad seeking referral for Analyst or Associate roles. Worth connecting?',
    initialDm:
      'Thanks, Pooja. I’m graduating 2026 and hoping for a KPMG India referral into Analyst or Associate roles (consulting / digital). I bring analytics + growth ops: Rs.2.75Cr pipeline, 500+ B2B clients via my venture. Referral or right TA contact?',
    followUpDm:
      'Hi Pooja — follow-up on KPMG Analyst referral. Happy to share a short ops + analytics proof doc. Worth sending?',
  },
  'linkedin:harry-john-9abb422a2': {
    connectionNote:
      'Hi Harry — your post on Power BI, automation & marketing analytics demand stood out. 2026 AI/ML grad seeking referral for Google marketing apprenticeship or growth roles. Open to connect?',
    initialDm:
      'Thanks, Harry. I’m a 2026 AI/ML grad and growth founder hoping for a Google Bengaluru referral — Digital Business Marketing Apprenticeship or Performance Marketing roles. Proof: Rs.40K test → 150+ leads, 54% CPL cut, Rs.2.75Cr pipeline. Referral or right recruiter?',
    followUpDm:
      'Hi Harry — follow-up on Google referral. I can share a one-page marketing analytics + automation breakdown. Useful for apprenticeship or growth reqs?',
  },
  'linkedin:anushreekothari': {
    connectionNote:
      'Hi Anushree — your “spotting problems from small signals” post resonated. 2026 AI/ML grad seeking referral for Revenue Analytics Associate at Netflix. Worth connecting?',
    initialDm:
      'Thanks, Anushree. I’m graduating 2026 and hoping for a Netflix India referral into Associate, APAC Revenue Analytics or Business Analyst roles. Proof: growth analytics operator — Rs.2.75Cr pipeline from Rs.40K, 54% CPL reduction. Referral or right hiring contact?',
    followUpDm:
      'Hi Anushree — follow-up on Netflix analytics referral. Happy to share a one-page revenue funnel case. Worth it for the APAC analytics associate route?',
  },
  'linkedin:vsharatnag': {
    connectionNote:
      'Hi Sharat — your IBM India talent partnership in Bengaluru stood out. 2026 AI/ML grad seeking referral for Business Analyst or AI entry roles. Open to connect?',
    initialDm:
      'Thanks, Sharat. I’m a 2026 AI/ML grad hoping for an IBM India referral into Business Analyst or entry-level AI/consulting roles. I’ve built LLM workflows and managed Rs.6L+ monthly ad budgets. Referral or right Bengaluru recruiter?',
    followUpDm:
      'Hi Sharat — follow-up on IBM referral. I can share a short AI automation + analytics proof doc. Useful for entry-level routes?',
  },
  'linkedin:urvashi-sharma-ba872118': {
    connectionNote:
      'Hi Urvashi — your BCG focus on TA strategy + data-driven hiring stood out. 2026 AI/ML grad seeking referral for Research Associate (BCG Vantage). Worth connecting?',
    initialDm:
      'Thanks, Urvashi. I’m graduating 2026 and hoping for a BCG referral into Research Associate — BCG Vantage, Bengaluru. I combine structured research with GTM proof: Rs.2.75Cr pipeline from Rs.40K test. Referral or right Vantage contact?',
    followUpDm:
      'Hi Urvashi — follow-up on BCG Vantage Research Associate referral. Happy to share a one-page research + market analysis sample. Worth sending?',
  },
  'linkedin:ramya-h-r-859155a': {
    connectionNote:
      'Hi Ramya — your Microsoft Bengaluru university recruiting work stood out. 2026 AI/ML grad seeking referral for Business Analyst or Growth Marketing roles. Open to connect?',
    initialDm:
      'Thanks, Ramya. I’m a 2026 AI/ML grad hoping for a Microsoft India referral into Business Analyst or Performance Marketing early-career roles. Proof: growth founder — Rs.40K → Rs.2.75Cr pipeline, 54% CPL cut. Referral or right grad recruiter?',
    followUpDm:
      'Hi Ramya — follow-up on Microsoft referral. I can share a one-page growth experiment breakdown. Useful for early-in-profession roles?',
  },
  'linkedin:poornima-ambrishan-4b01081': {
    connectionNote:
      'Hi Poornima — your Deloitte TA work + live Bengaluru Change Management Analyst role stood out. 2026 AI/ML grad seeking referral. Worth connecting?',
    initialDm:
      'Thanks, Poornima. I’m graduating 2026 and hoping for a referral into Deloitte’s Bengaluru Change Management Analyst role. I bring analytics + delivery focus — Rs.2.75Cr pipeline from Rs.40K test. Could you refer me or point me to the req owner?',
    followUpDm:
      'Hi Poornima — follow-up on Deloitte Analyst referral (Change Management, Bengaluru). Happy to share a short transformation + analytics case. Worth it?',
  },
  'linkedin:nandini-7770321b2': {
    connectionNote:
      'Hi Nandini — your BCG X recruiting + growth-through-people focus stood out. 2026 AI/ML grad seeking referral for Research Associate routes. Open to connect?',
    initialDm:
      'Thanks, Nandini. I’m a 2026 AI/ML grad hoping for a BCG X referral into Research Associate or Business Analyst paths in Bengaluru. Proof: structured analysis + founder GTM — Rs.2.75Cr pipeline, 54% CPL cut. Referral or right BCG X contact?',
    followUpDm:
      'Hi Nandini — follow-up on BCG X referral. I can share a one-page research sample + growth metrics. Useful for Vantage / analyst routes?',
  },
  'linkedin:subrat-tripathi-25b715b2': {
    connectionNote:
      'Hi Subrat — your McKinsey India recruiting work stood out. 2026 AI/ML grad seeking referral for Business Analyst (McKinsey Digital). Worth connecting?',
    initialDm:
      'Thanks, Subrat. I’m graduating 2026 and hoping for a McKinsey India referral into Business Analyst — McKinsey Digital, Bengaluru. I combine analytics with AI GTM execution — Rs.2.75Cr pipeline from Rs.40K. Referral or right student programs contact?',
    followUpDm:
      'Hi Subrat — follow-up on McKinsey Digital BA referral. Happy to share a concise case on market analysis + pipeline build. Worth sending?',
  },
  'linkedin:ektagirdhar02': {
    connectionNote:
      'Hi Ekta — your KPMG Risk Advisory hiring scope + Goldman lens stood out. 2026 AI/ML grad seeking referral for Analyst roles. Open to connect?',
    initialDm:
      'Thanks, Ekta. I’m a 2026 AI/ML grad hoping for a KPMG Risk Advisory referral into Analyst or Associate roles. Proof: risk-aware growth ops — Rs.2.75Cr pipeline with disciplined Rs.40K test budget, 54% CPL cut. Referral or right Risk Advisory contact?',
    followUpDm:
      'Hi Ekta — follow-up on KPMG Risk Advisory Analyst referral. I can share a one-page on controlled experiment design + results. Useful?',
  },
  'linkedin:divya-dogga-a118b245': {
    connectionNote:
      'Hi Divya — your Salesforce talent advisory work stood out. 2026 AI/ML grad in Bengaluru seeking referral for Content Marketing Analyst (JR326182). Worth connecting?',
    initialDm:
      'Thanks, Divya. I’m graduating 2026 and hoping for a Salesforce referral into Content Marketing Analyst, Bengaluru. I’m a B2B growth founder — Rs.6L+ ad spend managed, 54% CPL cut, Rs.2.75Cr pipeline from Rs.40K. Referral or right owner for JR326182?',
    followUpDm:
      'Hi Divya — follow-up on Content Marketing Analyst referral. Happy to share content + funnel performance proof. Worth it for JR326182?',
  },
  'linkedin:shruti-bhardwaj-a92ba11b8': {
    connectionNote:
      'Hi Shruti — your Adobe tech/product/design hiring in Bengaluru stood out. 2026 AI/ML grad seeking referral for Marketing Analyst or Growth roles. Open to connect?',
    initialDm:
      'Thanks, Shruti. I’m a 2026 AI/ML grad hoping for an Adobe Bengaluru referral into Marketing Insights Analyst or Performance Marketing roles. Proof: Rs.40K → Rs.2.75Cr pipeline, 54% CPL reduction. Referral or right grad recruiter?',
    followUpDm:
      'Hi Shruti — follow-up on Adobe referral. I can share a one-page growth analytics breakdown. Useful for India university pipeline?',
  },
  'linkedin:shraddhaapte': {
    connectionNote:
      'Hi Shraddha — your Amazon Bengaluru recruiting partnership stood out. 2026 AI/ML grad seeking referral for GO-AI ML Data Operations Associate. Worth connecting?',
    initialDm:
      'Thanks, Shraddha. I’m graduating 2026 and hoping for an Amazon referral into ML Data Operations Associate (GO-AI), Bengaluru. I’ve run data-heavy growth ops at scale (500+ clients, LLM workflows). Referral or right recruiter for the live role?',
    followUpDm:
      'Hi Shraddha — follow-up on Amazon ML Data Ops referral. Happy to share ops + automation proof from my venture work. Worth a look?',
  },
  'linkedin:anuj-kumar-47239945': {
    connectionNote:
      'Hi Anuj — your mix of tech consulting TA + career coaching stood out. 2026 AI/ML grad seeking referral for Accenture AI Associate role. Open to connect?',
    initialDm:
      'Thanks, Anuj. I’m a 2026 AI/ML grad targeting Accenture’s live Bengaluru AI/ML Computational Science Associate role. Proof: Rs.6L+ ad budgets, 54% CPL cut on Rs.40K test, Rs.2.75Cr pipeline. Could you refer me or route me to the hiring team?',
    followUpDm:
      'Hi Anuj — follow-up on Accenture AI Associate referral. I can share a one-page technical + GTM proof doc. Useful for the Bengaluru req?',
  },
  'linkedin:prathima-uthukota-a59458240': {
    connectionNote:
      'Hi Prathima — your IBM Bengaluru TA work stood out. 2026 AI/ML grad seeking referral for Business Analyst or AI entry roles. Worth connecting?',
    initialDm:
      'Thanks, Prathima. I’m graduating 2026 and hoping for an IBM India referral into Business Analyst or entry-level AI/consulting roles. I combine LLM workflow design with growth analytics — Rs.2.75Cr pipeline from Rs.40K. Referral or right contact?',
    followUpDm:
      'Hi Prathima — follow-up on IBM referral. Happy to share a short AI + analytics proof doc. Worth sending for entry-level routes?',
  },
  'linkedin:tusharkhatod': {
    connectionNote:
      'Hi Tushar — your EMEA & India early-career recruiting at Samsara stood out. 2026 AI/ML grad seeking referral for Analyst or Growth roles. Open to connect?',
    initialDm:
      'Thanks, Tushar. I’m a 2026 AI/ML grad in Bengaluru hoping for a Samsara referral into Business Analyst, AI, or Growth Marketing roles. Proof: IoT-adjacent ops scale — 27 franchise deals in 6 months + Rs.2.75Cr pipeline from Rs.40K test. Referral or India early-career contact?',
    followUpDm:
      'Hi Tushar — follow-up on Samsara referral. I can share a one-page on ops + growth experiment results. Useful for India early-career reqs?',
  },
  'linkedin:thetechrecruiter01': {
    connectionNote:
      'Hi Hass — your Google sourcing across AI agents & marketing analytics stood out. 2026 AI/ML grad seeking referral for marketing apprenticeship or growth roles. Worth connecting?',
    initialDm:
      'Thanks, Hass. I’m graduating 2026 and hoping for a Google India referral — Digital Business Marketing Apprenticeship or Performance Marketing roles. Proof: Rs.40K → 150+ leads, 54% CPL cut, Rs.2.75Cr pipeline. Referral or right Google TA contact?',
    followUpDm:
      'Hi Hass — follow-up on Google marketing referral. Happy to share a one-page on analytics + automation work. Useful for apprenticeship reqs?',
  },
  'linkedin:dhruti-shah-a38a1aaa': {
    connectionNote:
      'Hi Dhruti — your “one plate at a time” line + Eternal referral culture stood out. 2026 AI/ML grad seeking Zomato referral for BA or Growth roles. Open to connect?',
    initialDm:
      'Thanks, Dhruti. I’m a 2026 AI/ML grad and founder hoping for a Zomato/Eternal employee referral into Business Analyst or Performance Marketing roles. Proof: Rs.40K test → Rs.2.75Cr pipeline, 54% CPL cut in 14 days. Could you refer or point me to the right route?',
    followUpDm:
      'Hi Dhruti — follow-up on Zomato referral. I can share the one-page growth experiment behind the CPL cut. Worth it for analytics/growth reqs?',
  },
  'linkedin:joannaaduran': {
    connectionNote:
      'Hi Joanna — your Meta recruiting across AI, marketing & ads stood out. 2026 AI/ML grad seeking referral for Marketing Science or AI GTM roles. Worth connecting?',
    initialDm:
      'Thanks, Joanna. I’m graduating 2026 (India) and hoping for a Meta referral into Marketing Science Partner or AI GTM Strategist early-career paths. Proof: Rs.40K → Rs.2.75Cr pipeline, 54% CPL cut, Rs.6L+ ad spend managed. Referral or right global early-career contact?',
    followUpDm:
      'Hi Joanna — follow-up on Meta referral. Happy to share a one-page marketing science + growth proof doc. Useful for India-eligible roles?',
  },
  'linkedin:tanvisaxena15': {
    connectionNote:
      'Hi Tanvi — your move from Microsoft to leading Deriv’s AI-first hiring stood out. 2026 AI/ML grad seeking referral for Analyst or AI GTM roles. Open to connect?',
    initialDm:
      'Thanks, Tanvi. I’m a 2026 AI/ML grad hoping for a Deriv referral into Business Analyst or AI GTM Strategist roles. Proof: built AI-assisted GTM systems — Rs.2.75Cr pipeline from Rs.40K, LLM workflow automation. Referral or right Deriv hiring contact?',
    followUpDm:
      'Hi Tanvi — follow-up on Deriv referral. I can share a one-page on AI-first GTM + analytics work. Worth it for Deriv’s AI careers route?',
  },
  'linkedin:neha-b-ab05a929': {
    connectionNote:
      'Hi Neha — your GCC-building work at ANSR stood out. 2026 AI/ML grad in Bengaluru seeking referral for Analyst or AI GTM roles. Worth connecting?',
    initialDm:
      'Thanks, Neha. I’m graduating 2026 and hoping for an ANSR / GCC referral into Business Analyst or AI GTM Strategist roles for Bengaluru-based teams. Proof: founder + growth operator — Rs.2.75Cr pipeline, 500+ B2B clients. Referral or right GCC contact?',
    followUpDm:
      'Hi Neha — follow-up on ANSR/GCC referral. Happy to share a short GTM + ops proof doc. Useful for early-career GCC roles?',
  },
  'linkedin:gaurav-jain-7aaa85a': {
    connectionNote:
      'Hi Gaurav — your GenAI / HR transformation work at PwC stood out. 2026 AI/ML grad seeking referral for Associate Tech Consulting (266325WD). Open to connect?',
    initialDm:
      'Thanks, Gaurav. I’m a 2026 AI/ML grad hoping for a PwC referral into Associate — Technology Consulting, Bengaluru (freshers welcome). Proof: AI GTM operator — Rs.40K → Rs.2.75Cr pipeline, 54% CPL cut, LLM workflow builds. Referral or right contact for 266325WD?',
    followUpDm:
      'Hi Gaurav — follow-up on PwC Tech Consulting referral. I can share a one-page on GenAI-assisted GTM work. Worth sending for the Bengaluru associate req?',
  },
  'linkedin:nitasha-seth-998123135': {
    connectionNote:
      'Hi Nitasha — your Netflix acquisition + platform product work stood out. 2026 AI/ML grad seeking internal referral for Revenue Analytics Associate. Worth connecting?',
    initialDm:
      'Thanks, Nitasha. I’m graduating 2026 and hoping for an internal Netflix referral into Associate, APAC Revenue Analytics or Business Analyst roles. I’ve run growth analytics at founder scale — Rs.2.75Cr pipeline from Rs.40K, 54% CPL cut. Could you refer or point me to TA?',
    followUpDm:
      'Hi Nitasha — follow-up on Netflix referral. Happy to share a one-page revenue funnel case aligned to acquisition analytics. Useful?',
  },
  'linkedin:arpitsingh17': {
    connectionNote:
      'Hi Arpit — your Apple India recruiting work stood out. 2026 AI/ML grad seeking referral for Analyst or ops roles in Bengaluru. Open to connect?',
    initialDm:
      'Thanks, Arpit. I’m a 2026 AI/ML grad hoping for an Apple India referral into Business Analyst or operations/analytics early-career roles in Bengaluru. Proof: scaled 500+ B2B clients + 10K orders with tight ops systems. Referral or right Apple TA contact?',
    followUpDm:
      'Hi Arpit — follow-up on Apple referral. I can share ops-scale proof from my venture work. Worth it for Bengaluru early-career routes?',
  },
  'linkedin:athul-jayakumar-683562166': {
    connectionNote:
      'Hi Athul — your EY GDS TA consulting work stood out. 2026 AI/ML grad seeking referral for entry-level AI/Data roles. Worth connecting?',
    initialDm:
      'Thanks, Athul. I’m graduating 2026 and hoping for an EY GDS referral into entry-level AI/Data or Business Analyst routes. Proof: Rs.40K → Rs.2.75Cr pipeline, LLM workflow automation, 54% CPL cut. Referral or right GDS contact?',
    followUpDm:
      'Hi Athul — follow-up on EY GDS referral. Happy to share a one-page AI + analytics proof doc. Useful for entry-level reqs?',
  },
  'linkedin:suchetajain': {
    connectionNote:
      'Hi Sucheta — your TA leadership background stood out. 2026 AI/ML grad seeking referral for Meta Marketing Science or Growth roles. Open to connect?',
    initialDm:
      'Thanks, Sucheta. I’m a 2026 AI/ML grad hoping for a referral into Meta India Marketing Science Partner or Performance Marketing early-career roles. Proof: Rs.40K → Rs.2.75Cr pipeline, 54% CPL cut. Referral or right Meta hiring contact?',
    followUpDm:
      'Hi Sucheta — follow-up on Meta referral. I can share a one-page marketing science proof doc. Worth it for India-eligible roles?',
  },
};

const LIMITS = { connectionNote: 200, initialDm: 400, followUpDm: 400 };

function main() {
  const queue = JSON.parse(fs.readFileSync(QUEUE, 'utf8'));
  let updated = 0;
  const missing = [];

  for (const lead of queue) {
    const draft = DRAFTS[lead.id];
    if (!draft) {
      missing.push(lead.id);
      continue;
    }
    lead.connectionNote = truncate(draft.connectionNote, LIMITS.connectionNote);
    lead.initialDm = truncate(draft.initialDm, LIMITS.initialDm);
    lead.followUpDm = truncate(draft.followUpDm, LIMITS.followUpDm);
    lead.connectionNoteEdited = true;
    lead.initialDmEdited = true;
    lead.followUpDmEdited = true;
    lead.dmRewrittenAt = new Date().toISOString();
    updated++;
  }

  fs.writeFileSync(QUEUE, `${JSON.stringify(queue, null, 2)}\n`, 'utf8');
  console.log(`Updated ${updated}/${queue.length} leads`);
  if (missing.length) console.warn('Missing drafts:', missing);

  for (const lead of queue) {
    const over = [];
    if (lead.connectionNote.length > LIMITS.connectionNote) over.push('connectionNote');
    if (lead.initialDm.length > LIMITS.initialDm) over.push('initialDm');
    if (lead.followUpDm.length > LIMITS.followUpDm) over.push('followUpDm');
    if (over.length) console.warn(lead.id, 'OVER LIMIT:', over);
  }
}

main();
