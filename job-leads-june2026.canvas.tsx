import React, { useMemo } from "react";
import {
  H1, H2, H3, Text, Stack, Row, Grid, Stat, Table,
  Pill, Select, TextInput, Divider, Callout, PieChart,
  useCanvasState, Link,
} from "cursor/canvas";

type Category = "REMOTE" | "ABROAD" | "BLR-HYBRID" | "BLR-ONSITE";

type Job = {
  role: string;
  company: string;
  category: Category;
  location: string;
  salaryDisplay: string;
  salaryMin: number;
  match: string;
  apply: string;
};

const ALL_JOBS: Job[] = [
  // ── REMOTE (Priority 1) ──────────────────────────────────────────────────
  {
    role: "Growth Marketing Associate / Demand Gen Analyst",
    company: "HubSpot",
    category: "REMOTE",
    location: "Remote (India)",
    salaryDisplay: "15–22 LPA",
    salaryMin: 15,
    match: "CRM + HubSpot hands-on experience; remote-first culture; fresh grad pathways",
    apply: "https://www.hubspot.com/careers",
  },
  {
    role: "Growth Marketing Analyst / Performance Marketing Assoc.",
    company: "Shopify",
    category: "REMOTE",
    location: "Remote (Global)",
    salaryDisplay: "CAD 65–90k (~39–54 LPA)",
    salaryMin: 39,
    match: "D2C + e-commerce performance marketing; AI/ML background rare combo",
    apply: "https://www.shopify.com/careers",
  },
  {
    role: "Marketing Manager – AI Solutions / Growth Marketing",
    company: "Databricks",
    category: "REMOTE",
    location: "Remote (Global)",
    salaryDisplay: "$70–100k (~58–83 LPA)",
    salaryMin: 58,
    match: "AI pipeline engineering (Jarvis + RAG) + performance marketing = rare dual-skill",
    apply: "https://www.databricks.com/company/careers",
  },
  {
    role: "Digital Marketing Analyst / Growth Marketing Associate",
    company: "Snowflake",
    category: "REMOTE",
    location: "Remote (Global)",
    salaryDisplay: "$65–95k (~54–79 LPA)",
    salaryMin: 54,
    match: "Technical marketer for data/AI audience; AI/ML degree a direct advantage",
    apply: "https://careers.snowflake.com",
  },
  {
    role: "Growth Marketing Manager / Digital Marketing Analyst",
    company: "Twilio",
    category: "REMOTE",
    location: "Remote (Global)",
    salaryDisplay: "$65–90k (~54–75 LPA)",
    salaryMin: 54,
    match: "WhatsApp Business API implementation + developer marketing experience",
    apply: "https://www.twilio.com/en-us/company/jobs",
  },
  {
    role: "Marketing Analyst / Growth Marketing Associate",
    company: "Stripe",
    category: "REMOTE",
    location: "Remote (US / Ireland / Global)",
    salaryDisplay: "$70–100k (~58–83 LPA)",
    salaryMin: 58,
    match: "Startup ecosystem experience (QD Prints) + AI/ML background",
    apply: "https://stripe.com/jobs",
  },
  {
    role: "Digital Marketing Specialist / MarTech Analyst",
    company: "Zoho",
    category: "REMOTE",
    location: "Remote / Chennai (India)",
    salaryDisplay: "14–22 LPA",
    salaryMin: 14,
    match: "Zoho CRM native expertise + performance marketing + AI/ML; promotes from within",
    apply: "https://careers.zohocorp.com",
  },

  // ── ABROAD (Priority 2) ──────────────────────────────────────────────────
  {
    role: "Associate Marketing Manager – Growth",
    company: "Google",
    category: "ABROAD",
    location: "USA (Mountain View / NYC)",
    salaryDisplay: "$85–115k (~70–95 LPA)",
    salaryMin: 70,
    match: "AI/ML degree + Rs. 2.75 Cr+ pipeline on Rs. 40K test spend differentiates from campus pool; H1-B available",
    apply: "https://careers.google.com",
  },
  {
    role: "Marketing Science Analyst / Growth Marketing",
    company: "Meta",
    category: "ABROAD",
    location: "USA (Menlo Park / NYC)",
    salaryDisplay: "$90–120k (~75–100 LPA)",
    salaryMin: 75,
    match: "ML degree + 3-year Meta Ads practitioner = exceptionally rare dual hire",
    apply: "https://www.metacareers.com",
  },
  {
    role: "Marketing Manager / Growth Analyst (Amazon Ads)",
    company: "Amazon",
    category: "ABROAD",
    location: "USA (Seattle / NYC)",
    salaryDisplay: "$80–110k (~65–90 LPA)",
    salaryMin: 65,
    match: "Campaign architecture + ROAS/CPL tracking; Amazon Ads new-grad pipeline active",
    apply: "https://www.amazon.jobs",
  },
  {
    role: "Marketing Cloud Associate / Growth Marketing",
    company: "Salesforce",
    category: "ABROAD",
    location: "USA (San Francisco / NYC)",
    salaryDisplay: "$75–100k (~62–83 LPA)",
    salaryMin: 62,
    match: "CRM + Marketing Cloud + AI/ML; Futureforce dedicated fresh-grad program",
    apply: "https://salesforce.com/company/careers",
  },
  {
    role: "Digital Marketing Analyst / Marketing Science",
    company: "Adobe",
    category: "ABROAD",
    location: "USA (San Jose / SF)",
    salaryDisplay: "$75–105k (~62–87 LPA)",
    salaryMin: 62,
    match: "GA4 + GTM + Meta Pixel hands-on + AI/ML; Kickstart graduate program",
    apply: "https://careers.adobe.com",
  },
  {
    role: "Digital Marketing Consultant / Marketing AI Analyst",
    company: "Accenture Song",
    category: "ABROAD",
    location: "UK (London)",
    salaryDisplay: "GBP 32–45k (~34–47 LPA)",
    salaryMin: 34,
    match: "AI + performance marketing = top 2026 hiring priority at Song; UK Grad Visa",
    apply: "https://www.accenture.com/gb-en/careers",
  },
  {
    role: "Analyst – Marketing and Customer Strategy",
    company: "Deloitte Digital UK",
    category: "ABROAD",
    location: "UK (London)",
    salaryDisplay: "GBP 35–45k (~37–47 LPA)",
    salaryMin: 37,
    match: "AI/ML + performance marketing + strategy; Skilled Worker visa sponsorship",
    apply: "https://www2.deloitte.com/uk/en/pages/careers",
  },
  {
    role: "Marketing Manager / Digital Marketing Analyst",
    company: "Amazon Canada",
    category: "ABROAD",
    location: "Canada (Toronto)",
    salaryDisplay: "CAD 70–95k (~42–57 LPA)",
    salaryMin: 42,
    match: "Strong PR / immigration pathway; Express Entry CRS points for high-skill roles",
    apply: "https://www.amazon.jobs",
  },
  {
    role: "Growth Marketing Analyst – Canada Office",
    company: "Shopify Canada",
    category: "ABROAD",
    location: "Canada (Ottawa / Toronto)",
    salaryDisplay: "CAD 65–90k (~39–54 LPA)",
    salaryMin: 39,
    match: "E-commerce marketing + AI/ML + real ROAS numbers; PGWP / LMIA pathway",
    apply: "https://www.shopify.com/careers",
  },
  {
    role: "Business Analyst – Marketing Analytics / AI Consulting",
    company: "Deloitte Canada",
    category: "ABROAD",
    location: "Canada (Toronto)",
    salaryDisplay: "CAD 65–85k (~39–51 LPA)",
    salaryMin: 39,
    match: "AI/ML + GTM strategy; international sponsorship available; Express Entry",
    apply: "https://apply.deloitte.com",
  },
  {
    role: "Digital Marketing Specialist / MarTech Analyst",
    company: "SAP Prague",
    category: "ABROAD",
    location: "Czech Republic (Prague)",
    salaryDisplay: "CZK 55–80k/mo (~22–32 LPA)",
    salaryMin: 22,
    match: "CRM + performance + AI/ML; EU Blue Card in 3 months; Czech not required",
    apply: "https://jobs.sap.com",
  },
  {
    role: "Digital Marketing Analyst / Marketing AI Consultant",
    company: "Accenture Prague",
    category: "ABROAD",
    location: "Czech Republic (Prague)",
    salaryDisplay: "CZK 50–72k/mo (~20–29 LPA)",
    salaryMin: 20,
    match: "EMEA Song delivery hub; English only; relocation support; EU Blue Card",
    apply: "https://www.accenture.com/cz-en/careers",
  },

  // ── BLR-HYBRID (Priority 3) ──────────────────────────────────────────────
  {
    role: "Digital Marketing Manager / Growth Marketing Associate",
    company: "Microsoft India",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "18–30 LPA",
    salaryMin: 18,
    match: "SaaS marketing + AI/ML fits Azure SMB; Microsoft LEAP early-career program",
    apply: "https://careers.microsoft.com",
  },
  {
    role: "Marketing Cloud / Growth Marketing Associate",
    company: "Salesforce India",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "16–24 LPA",
    salaryMin: 16,
    match: "CRM expertise + performance marketing; Futureforce designed for fresh grads",
    apply: "https://salesforce.com/company/careers",
  },
  {
    role: "Growth Marketing Manager / Performance Marketing Lead",
    company: "Razorpay",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "16–28 LPA",
    salaryMin: 16,
    match: "Full-funnel + WhatsApp API + AI/ML; fintech performance at scale; equity comp",
    apply: "https://razorpay.com/jobs/",
  },
  {
    role: "Digital Marketing Analyst / Performance Marketing Specialist",
    company: "PhonePe",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "15–24 LPA",
    salaryMin: 15,
    match: "Meta Ads + Google Ads + full-funnel architecture at fintech India-scale",
    apply: "https://phonepe.com/en/careers.html",
  },
  {
    role: "Growth Marketing Associate / Performance Marketing Analyst",
    company: "Swiggy",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "14–22 LPA",
    salaryMin: 14,
    match: "F&B client performance experience + AI/ML; hyper-local growth campaigns",
    apply: "https://careers.swiggy.com",
  },
  {
    role: "Marketing Manager – Growth & Performance",
    company: "Flipkart",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "16–26 LPA",
    salaryMin: 16,
    match: "Performance marketing + AI/ML + full-funnel campaign architecture; active campus hiring",
    apply: "https://www.flipkartcareers.com",
  },
  {
    role: "Growth Marketing Associate / Marketing Analytics Analyst",
    company: "Freshworks",
    category: "BLR-HYBRID",
    location: "Bangalore / Chennai (Hybrid)",
    salaryDisplay: "14–22 LPA",
    salaryMin: 14,
    match: "SaaS marketing (LogicLaunch) + CRM setup (HubSpot, Zoho) + AI/ML",
    apply: "https://careers.freshworks.com",
  },
  {
    role: "Growth Marketing Manager / Performance Marketing Lead",
    company: "Meesho",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "15–25 LPA",
    salaryMin: 15,
    match: "Organic + paid combination; social commerce at tier-2/3 India scale",
    apply: "https://meesho.io/careers",
  },
  {
    role: "Digital Marketing Analyst / Performance Marketing Assoc.",
    company: "CRED",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "14–22 LPA",
    salaryMin: 14,
    match: "Audience segmentation + Meta Ads + AI/ML; premium HNI segment targeting",
    apply: "https://careers.cred.club",
  },
  {
    role: "Growth Marketing Analyst / Performance Marketing Assoc.",
    company: "Zepto",
    category: "BLR-HYBRID",
    location: "Mumbai / Bangalore (Hybrid)",
    salaryDisplay: "14–22 LPA",
    salaryMin: 14,
    match: "Performance marketing + WhatsApp automation + AI/ML; hyper-growth culture",
    apply: "https://www.zepto.com/careers",
  },
  {
    role: "Digital Marketing Analyst / Growth Marketing Associate",
    company: "Groww",
    category: "BLR-HYBRID",
    location: "Bangalore (Hybrid)",
    salaryDisplay: "14–22 LPA",
    salaryMin: 14,
    match: "Full-funnel + audience segmentation + AI/ML; fintech new-investor marketing",
    apply: "https://groww.in/p/careers",
  },

  // ── BLR-ONSITE (Priority 4) ──────────────────────────────────────────────
  {
    role: "Associate Marketing Manager – Growth & Performance",
    company: "Google India",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "18–28 LPA",
    salaryMin: 18,
    match: "AI/ML degree + Meta + Google Ads expertise = direct fit; campus / off-campus",
    apply: "https://careers.google.com",
  },
  {
    role: "Marketing Science Partner / Growth Analyst",
    company: "Meta India",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "20–32 LPA",
    salaryMin: 20,
    match: "3yr Meta Ads practitioner + AI/ML degree = rare dual-skill; New Grad track",
    apply: "https://www.metacareers.com",
  },
  {
    role: "Marketing Manager – Performance & Growth (Amazon Ads)",
    company: "Amazon India",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "18–30 LPA",
    salaryMin: 18,
    match: "Data-first mindset + GTM + financial modeling = Amazon LP Dive Deep alignment",
    apply: "https://www.amazon.jobs",
  },
  {
    role: "Growth Marketing Associate / Marketing Analyst",
    company: "Netflix India",
    category: "BLR-ONSITE",
    location: "Bangalore / Mumbai",
    salaryDisplay: "20–35 LPA",
    salaryMin: 20,
    match: "Performance marketing + creative strategy + AI/ML; APAC team expansion",
    apply: "https://jobs.netflix.com",
  },
  {
    role: "Digital Marketing Analyst / Marketing Insights Analyst",
    company: "Adobe India",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "17–27 LPA",
    salaryMin: 17,
    match: "GA4 + GTM + Meta Pixel + AI/ML; Experience Cloud team; New Grad program",
    apply: "https://careers.adobe.com",
  },
  {
    role: "Business Analyst (Marketing & Sales / Digital)",
    company: "McKinsey & Company",
    category: "BLR-ONSITE",
    location: "Bangalore / Delhi",
    salaryDisplay: "18–24 LPA",
    salaryMin: 18,
    match: "12-step McKinsey-level market analysis + AI/ML + real commercial impact",
    apply: "https://www.mckinsey.com/careers",
  },
  {
    role: "Associate / Junior Consultant – Marketing & Digital",
    company: "BCG",
    category: "BLR-ONSITE",
    location: "Bangalore / Mumbai",
    salaryDisplay: "18–26 LPA",
    salaryMin: 18,
    match: "BCG X + Digital Advantage; technical + business hybrid = rare for a fresher",
    apply: "https://careers.bcg.com",
  },
  {
    role: "Assoc. Product Manager / Marketing Analytics Analyst",
    company: "Walmart Global Tech India",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "18–30 LPA (USD-benchmarked)",
    salaryMin: 18,
    match: "USD-benchmarked salary; marketing analytics + AI; active 2026 campus hiring",
    apply: "https://careers.walmart.com",
  },
  {
    role: "Digital Marketing Analyst / Customer Acquisition Analyst",
    company: "American Express India",
    category: "BLR-ONSITE",
    location: "Bangalore / Gurugram",
    salaryDisplay: "16–24 LPA",
    salaryMin: 16,
    match: "USD-budgeted campaigns; performance marketing + CRM + funnel experience",
    apply: "https://jobs.americanexpress.com",
  },
  {
    role: "Growth Marketing Manager / Product Marketing Analyst",
    company: "Intuit India",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "18–28 LPA (USD-benchmarked)",
    salaryMin: 18,
    match: "SaaS marketing (LogicLaunch) + AI/ML background; USD-benchmarked compensation",
    apply: "https://jobs.intuit.com",
  },
  {
    role: "Marketing Technology Analyst / Digital Growth Associate",
    company: "Target India",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "17–26 LPA (USD-benchmarked)",
    salaryMin: 17,
    match: "MarTech + AI + analytics for Target US global digital marketing operations",
    apply: "https://corporate.target.com/careers",
  },
  {
    role: "Performance Marketing Analyst / Growth Analyst",
    company: "Deloitte India",
    category: "BLR-ONSITE",
    location: "Bangalore / Hyderabad",
    salaryDisplay: "10–16 LPA (→ 20–30 LPA)",
    salaryMin: 10,
    match: "CMO Advisory + Marketing Analytics practice; negotiate to 13+ LPA at entry",
    apply: "https://apply.deloitte.com",
  },
  {
    role: "Analyst – Digital Marketing / AI & Analytics",
    company: "Accenture India (Song)",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "9–15 LPA (→ 18–28 LPA)",
    salaryMin: 9,
    match: "World's largest marketing agency; AI/ML + performance; negotiate entry band up",
    apply: "https://www.accenture.com/in-en/careers",
  },
  {
    role: "Digital Marketing Analyst / AI Marketing Consultant",
    company: "IBM India (iX)",
    category: "BLR-ONSITE",
    location: "Bangalore",
    salaryDisplay: "9–14 LPA (→ 18–25 LPA)",
    salaryMin: 9,
    match: "Watson Advertising + AI/ML + ad performance; very active 2026 campus recruiting",
    apply: "https://www.ibm.com/in-en/employment/",
  },
  {
    role: "Digital Strategy Analyst / Performance Marketing Assoc.",
    company: "Publicis Sapient India",
    category: "BLR-ONSITE",
    location: "Bangalore / Gurugram",
    salaryDisplay: "10–15 LPA (→ 20–28 LPA)",
    salaryMin: 10,
    match: "SPEED model; marketing strategy + AI/ML + hands-on campaign execution",
    apply: "https://www.publicissapient.com/careers",
  },
];

const CATEGORY_LABEL: Record<Category, string> = {
  REMOTE: "Remote",
  ABROAD: "Abroad",
  "BLR-HYBRID": "BLR-Hybrid",
  "BLR-ONSITE": "BLR-Onsite",
};

const CATEGORY_OPTIONS = [
  { value: "ALL", label: "All categories" },
  { value: "REMOTE", label: "Remote (priority 1)" },
  { value: "ABROAD", label: "Abroad (priority 2)" },
  { value: "BLR-HYBRID", label: "BLR-Hybrid (priority 3)" },
  { value: "BLR-ONSITE", label: "BLR-Onsite (priority 4)" },
];

const SALARY_OPTIONS = [
  { value: "0", label: "Any salary" },
  { value: "13", label: "13+ LPA" },
  { value: "15", label: "15+ LPA" },
  { value: "18", label: "18+ LPA" },
  { value: "20", label: "20+ LPA" },
  { value: "39", label: "39+ LPA (foreign equiv.)" },
  { value: "54", label: "54+ LPA (foreign equiv.)" },
];

export default function JobLeadsDashboard() {
  const [category, setCategory] = useCanvasState("category", "ALL");
  const [minSalary, setMinSalary] = useCanvasState("minSalary", "0");
  const [search, setSearch] = useCanvasState("search", "");

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return ALL_JOBS.filter((j) => {
      if (category !== "ALL" && j.category !== category) return false;
      if (parseInt(minSalary, 10) > j.salaryMin) return false;
      if (q) {
        return (
          j.role.toLowerCase().includes(q) ||
          j.company.toLowerCase().includes(q) ||
          j.location.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [category, minSalary, search]);

  const counts = useMemo(
    () => ({
      remote: ALL_JOBS.filter((j) => j.category === "REMOTE").length,
      abroad: ALL_JOBS.filter((j) => j.category === "ABROAD").length,
      hybrid: ALL_JOBS.filter((j) => j.category === "BLR-HYBRID").length,
      onsite: ALL_JOBS.filter((j) => j.category === "BLR-ONSITE").length,
    }),
    []
  );

  const tableRows = filtered.map((j) => [
    <Text size="small" key={`role-${j.company}-${j.role}`}>{j.role}</Text>,
    <Text size="small" weight="semibold" key={`co-${j.company}-${j.role}`}>{j.company}</Text>,
    <Pill size="sm" active={j.category === "REMOTE"} key={`cat-${j.company}-${j.role}`}>
      {CATEGORY_LABEL[j.category]}
    </Pill>,
    <Text size="small" tone="secondary" key={`loc-${j.company}-${j.role}`}>{j.location}</Text>,
    <Text size="small" weight="medium" key={`sal-${j.company}-${j.role}`}>{j.salaryDisplay}</Text>,
    <Text size="small" tone="secondary" key={`match-${j.company}-${j.role}`}>{j.match}</Text>,
    <Link href={j.apply} key={`apply-${j.company}-${j.role}`}>Apply</Link>,
  ]);

  const rowTones = filtered.map((j) => {
    if (j.category === "REMOTE") return "success" as const;
    if (j.category === "ABROAD") return "info" as const;
    return undefined;
  });

  return (
    <Stack gap={20} style={{ padding: 24, maxWidth: 1280, margin: "0 auto" }}>
      {/* ── Header ─────────────────────────────────────────────────────────── */}
      <Stack gap={4}>
        <H1>Job Leads — June 2026</H1>
        <Text tone="secondary">
          V. Sai Kavshik · B.Tech CS AI/ML · Founder QD Prints LLP ·{" "}
          <Text weight="semibold" tone="secondary" as="span">Rs. 2.75 Cr+ pipeline on Rs. 40K test spend</Text> ·{" "}
          Target: 13+ LPA / USD equiv.
        </Text>
      </Stack>

      {/* ── Stats ──────────────────────────────────────────────────────────── */}
      <Grid columns={5} gap={12}>
        <Stat value={ALL_JOBS.length} label="Total Leads" />
        <Stat value={counts.remote} label="Remote" tone="success" />
        <Stat value={counts.abroad} label="Abroad" tone="info" />
        <Stat value={counts.hybrid} label="BLR-Hybrid" />
        <Stat value={counts.onsite} label="BLR-Onsite" />
      </Grid>

      <Divider />

      {/* ── Filters + Distribution ─────────────────────────────────────────── */}
      <Grid columns="1fr 200px" gap={24} align="start">
        <Stack gap={10}>
          <H2>Filter</H2>
          <Row gap={10} wrap>
            <Select
              value={category}
              onChange={setCategory}
              options={CATEGORY_OPTIONS}
              style={{ minWidth: 190 }}
            />
            <Select
              value={minSalary}
              onChange={setMinSalary}
              options={SALARY_OPTIONS}
              style={{ minWidth: 180 }}
            />
            <TextInput
              value={search}
              onChange={setSearch}
              placeholder="Search role or company..."
              style={{ minWidth: 220 }}
            />
          </Row>
          <Text tone="tertiary" size="small">
            {filtered.length} of {ALL_JOBS.length} roles · Priority: Remote → Abroad → BLR-Hybrid → BLR-Onsite
          </Text>
        </Stack>
        <Stack gap={8}>
          <H3>By category</H3>
          <PieChart
            size={170}
            donut
            data={[
              { label: "Remote", value: counts.remote, tone: "success" },
              { label: "Abroad", value: counts.abroad, tone: "info" },
              { label: "BLR-Hybrid", value: counts.hybrid },
              { label: "BLR-Onsite", value: counts.onsite, tone: "neutral" },
            ]}
          />
        </Stack>
      </Grid>

      {/* ── Main table ─────────────────────────────────────────────────────── */}
      <Table
        headers={["Role", "Company", "Category", "Location", "Salary", "Why It Fits", "Apply"]}
        rows={tableRows}
        rowTone={rowTones}
        striped
        stickyHeader
        emptyMessage="No roles match your current filters."
      />

      {/* ── Application strategy ───────────────────────────────────────────── */}
      <Callout tone="info" title="Application Strategy (from Job Opportunities Guide)">
        Lead every application with your Rs. 2.75 Cr+ pipeline on Rs. 40K test spend and Rs.266 CPL — most freshers have zero proof
        of commercial impact. For remote roles (HubSpot, Shopify, Databricks, Snowflake), apply
        first — no visa, no relocation. For FAANG India: campus recruiting or LinkedIn referrals
        with a ROAS-led cover letter. Negotiate to the top of the band, not the midpoint — your
        Indium Group results (Rs.26.5L savings) are a negotiation asset.
      </Callout>
    </Stack>
  );
}
