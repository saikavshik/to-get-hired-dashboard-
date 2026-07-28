const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.workable.com/view/pN612jn2u8crCKcg23VNTU/b2b-gtm-and-growth-marketer-%7C-fully-remote-%7C-ai-first-%7C-full-time-in-bengaluru-at-passion.io";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Passion_io__B2B_GTM_and_Growth_Marketer");

const coverLetter = `Dear Hiring Team,

I am applying for the B2B GTM and Growth Marketer role at Passion.io. The role is a strong fit because my experience sits at the intersection of hard-to-reach buyer access, founder-led GTM execution, AI-assisted research systems, CRM discipline, and direct-response growth.

I have built and supported B2B motions across franchise expansion, performance marketing, and client acquisition. For Kun Rolls, I helped expand signed franchise deals from 1 to 27 in six months through market mapping, direct outreach, follow-up discipline, and founder/operator-level conversations. For Indium Group, I helped generate 150+ leads from a Rs. 40,000 test budget and influence Rs. 2.75Cr+ in pipeline in 14 days. These projects taught me how to identify the buyer, build a practical motion, track the funnel, and keep improving until meetings and pipeline move.

The AI-first part of this role is also directly aligned with how I work. I use research automation for buyer mapping, competitor scans, outreach personalization, lead enrichment, and GTM synthesis, and I have built LLM-based assistant workflows such as Jarvis and Iris. I would bring that operator mindset to building agentic outbound and founder-led GTM systems around YouAI and Matt's platform.

Thank you for considering my application. I would welcome the opportunity to help Passion.io build a repeatable B2B engine that creates access to the right founders, owners, and SMB buyers.

Sincerely,
V. Sai Kavshik`;

const summary = "AI GTM and product-growth operator with hands-on founder-led growth, B2B outreach, CRM automation, performance marketing, and AI workflow experience. Built and supported measurable GTM motions including 27 signed franchise deals for Kun Rolls, 150+ leads and Rs. 2.75Cr+ pipeline influenced for Indium Group, and QD Prints growth to 500+ clients and 10,000+ orders. Strong fit for AI-first B2B GTM, outbound research automation, buyer mapping, founder-led messaging, and funnel execution.";
const resultAnswer = "Franchise owners/SMB buyers; direct outreach and follow-up; helped grow Kun Rolls from 1 to 27 signed franchise deals.";
const agenticAnswer = "AI buyer-mapping workflow: lead notes, personalization drafts, CRM summaries automated; final targeting stayed human.";
const mistakeAnswer = "Early in my founder work, I moved too fast on a campaign/follow-up setup without tightening the CRM status definitions first. Leads came in, but the team did not have a clean enough view of which ones were sales-ready, pending, duplicate, or low-intent. I fixed it by rebuilding the status stages, adding source and owner discipline, creating a simple follow-up cadence, and reviewing the funnel daily until the team had a reliable operating rhythm. Since then, I treat tracking structure as part of the launch, not an afterthought.";

async function fillIfPresent(page, selector, value) {
  const loc = page.locator(selector).first();
  if (await loc.count()) {
    await loc.fill(value);
  }
}

async function clickRadioByNameAndIndex(page, name, index) {
  const label = page.locator(`label:has(input[type="radio"][name="${name}"])`).nth(index);
  await label.click({ force: true });
}

(async () => {
  fs.mkdirSync(evidenceDir, { recursive: true });
  const browser = await chromium.launch({
    headless: false,
    executablePath: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  });
  const page = await browser.newPage({ viewport: { width: 1365, height: 900 } });
  page.setDefaultTimeout(30000);

  await page.goto(url, { waitUntil: "domcontentloaded" });
  const acceptCookies = page.locator('[data-ui="cookie-consent-accept"]');
  if (await acceptCookies.first().isVisible().catch(() => false)) {
    await acceptCookies.first().click();
  }
  if (!(await page.locator("#firstname").first().isVisible().catch(() => false))) {
    await page.locator('[data-ui="overview-apply-now"]').click({ force: true });
  }
  await page.locator("#firstname").waitFor({ state: "visible" });

  await fillIfPresent(page, "#firstname", "V Sai");
  await fillIfPresent(page, "#lastname", "Kavshik");
  await fillIfPresent(page, "#email", "vsaikavshik2004@gmail.com");
  await fillIfPresent(page, "#headline", "AI GTM & Growth Operator | B2B Outreach, Research Automation, CRM & Performance Marketing");
  await fillIfPresent(page, 'input[name="phone"]', "+917892848358");
  await fillIfPresent(page, "#address", "Bangalore, Karnataka, India");
  await fillIfPresent(page, "#city", "Bangalore");
  await fillIfPresent(page, "#postcode", "560064");
  await fillIfPresent(page, "#country", "India");
  await fillIfPresent(page, "#summary", summary);
  await page.locator('input[type="file"]').setInputFiles(cvPath);
  await fillIfPresent(page, "#cover_letter", coverLetter);

  await clickRadioByNameAndIndex(page, "QA_12090928", 0);
  await fillIfPresent(page, "#QA_12090929", resultAnswer);
  await fillIfPresent(page, "#QA_12090930", agenticAnswer);
  await fillIfPresent(page, "#QA_12090931", mistakeAnswer);
  await clickRadioByNameAndIndex(page, "QA_12090932", 0);
  await clickRadioByNameAndIndex(page, "QA_12090952", 0);

  const preSubmitPath = path.join(evidenceDir, "pre_submit_SR284740_Passion_io_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  await page.locator('[data-ui="apply-button"]').click();
  for (let attempt = 0; attempt < 30; attempt += 1) {
    await page.waitForTimeout(1000);
    const text = await page.locator("body").innerText().catch(() => "");
    if (!/Submitting/i.test(text)) break;
  }
  await page.waitForTimeout(3000);

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_SR284740_Passion_io.png");
  await page.screenshot({ path: resultPath, fullPage: true });

  const outcome = {
    url: page.url(),
    title: await page.title(),
    resultTextStart: resultText.slice(0, 2000),
    resultTextEnd: resultText.slice(-2000),
    preSubmitPath,
    resultPath,
    submitted: /thank|received|success|application submitted|thanks for applying/i.test(resultText),
    blocked: /captcha|verification|security code|verify|required/i.test(resultText) && !/thank|received|success|application submitted|thanks for applying/i.test(resultText),
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_SR284740.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
