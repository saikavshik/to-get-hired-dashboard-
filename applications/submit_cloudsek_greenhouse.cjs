const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://job-boards.greenhouse.io/cloudsek/jobs/5812576004";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "CloudSEK__Marketing_Operations_and_Performance_Analyst");
const manualResume = `V. Sai Kavshik
Bangalore, India | vsaikavshik2004@gmail.com | +91 78928 48358 | https://www.linkedin.com/in/v-s-kavshik

AI GTM & Product Growth Operator | Performance Marketing, CRM Automation & LLM Workflows

SUMMARY
Early-career AI GTM and product-growth operator with 0-2 years of hands-on consulting, founder-led growth, marketing operations, CRM automation, performance marketing, and research automation experience alongside B.Tech CSE-AIML. Built practical GTM systems across real estate, education, SaaS, food, and merchandise businesses, including Rs. 2.75Cr+ pipeline influenced in 14 days, Rs. 6L+ monthly ad spend managed, 500+ clients served through QD Prints, and 10,000+ orders fulfilled.

EXPERIENCE
Indium Group - Growth Marketing Consultant, Marga Consultancy | Dec 2025 - Jun 2026
- Led a focused acquisition sprint across audience targeting, landing-funnel improvements, campaign tracking, and reporting.
- Generated 150+ leads from a Rs. 40,000 test budget, reduced CPL by 54%, produced 51% sales-ready leads, 27 site visits, and Rs. 2.75Cr+ pipeline influenced in 14 days.

QD & Co - Founder, AI GTM & Growth Automation | 2024 - 2026
- Managed Rs. 6L+ monthly ad spend across real estate, SaaS, education, and food brands.
- Connected ads, CRM tracking, landing pages, reporting, and AI-assisted workflows to improve follow-up consistency.

QD Prints LLP - Founder & CEO | Jan 2024 - 2026
- Grew a corporate merchandise business from zero to 500+ clients and 10,000+ orders.
- Owned acquisition, pricing, operations, client communication, and delivery.

Kun Rolls - B2B Business Development & Growth Operations Manager | Jan 2024 - Jun 2024
- Built franchise expansion mapping, outreach systems, and follow-up discipline.
- Helped grow signed franchise deals from 1 to 27 in six months.

Roboprenr - Growth & GTM Strategist, Marga Consultancy | Jan 2025 - Jun 2025
- Built local digital presence across Google Business, website, local listings, and search content.
- Supported 27+ student enrollments worth about Rs. 19L with zero ad spend.

Daksha School of Design - Education Growth Consultant, Marga Consultancy | Oct 2025 - Jun 2026
- Launched Facebook and Google acquisition funnels for parent and student audiences.

Netri LMS - GTM Research & Enrollment Strategy Consultant, Marga Consultancy | Oct 2025 - Jun 2026
- Mapped STEAM education market, competitors, and enrollment strategy; supported campaign planning and performance marketing.

SKILLS
Growth & GTM: Product growth, GTM strategy, performance marketing, campaign architecture, lead generation, conversion optimization, local SEO/AEO/GEO, go-to-market research.
Marketing Operations: CRM automation, lead tracking, funnel reporting, GA4, GTM, Meta Ads, Google Ads, LinkedIn Ads, HubSpot, Zoho CRM, WhatsApp Business API.
AI & Automation: LLM workflows, AI automation strategy, prompt orchestration, n8n, Zapier, Make.com, dashboard/reporting workflows, research automation.
Research Automation: company intelligence, market mapping, competitor scans, hiring signals, lead enrichment, customer pain-point synthesis, GTM prioritization.

EDUCATION
B.Tech Computer Science Engineering, AI/ML Specialization - Presidency University, Bangalore | 2022 - 2026

PROJECTS
Jarvis - Personal AI assistant using LLMs and workflow automation for tool use, calls, and everyday task automation.
Iris - Desktop AI helper with voice interaction and local task support.`;

(async () => {
  fs.mkdirSync(evidenceDir, { recursive: true });
  const browser = await chromium.launch({
    headless: false,
    executablePath: "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  });
  const page = await browser.newPage({ viewport: { width: 1365, height: 900 } });
  page.setDefaultTimeout(30000);

  const responseLog = [];
  page.on("response", (response) => {
    const responseUrl = response.url();
    if (/greenhouse|job-boards|application|candidate|submit/i.test(responseUrl)) {
      responseLog.push({ url: responseUrl, status: response.status() });
    }
  });

  await page.goto(url, { waitUntil: "domcontentloaded" });
  await page.getByTestId("resume-text").click({ force: true });
  await page.waitForTimeout(1000);
  await page.locator("#resume_text").waitFor({ state: "attached", timeout: 10000 });
  await page.locator("#resume_text").fill(manualResume);

  await page.locator("#first_name").click();
  await page.keyboard.press("Control+A");
  await page.keyboard.type("V Sai");
  await page.locator("#last_name").click();
  await page.keyboard.press("Control+A");
  await page.keyboard.type("Kavshik");
  await page.locator("#email").click();
  await page.keyboard.press("Control+A");
  await page.keyboard.type("vsaikavshik2004@gmail.com");

  const country = page.locator("#country");
  await country.click();
  await page.keyboard.press("Control+A");
  await page.keyboard.type("India");
  await page.keyboard.press("Enter");
  await page.locator("#phone").click();
  await page.keyboard.press("Control+A");
  await page.keyboard.type("+91 78928 48358");
  await page.locator("#question_15498006004").fill("0 LPA fixed; student/founder-led project and consulting income");
  await page.locator("#question_15498007004").fill("18 LPA");
  await page.locator("#question_15498008004").fill("0-15 days");
  await page.locator("#question_15498009004").fill("https://www.linkedin.com/in/v-s-kavshik");

  const preSubmitPath = path.join(evidenceDir, "pre_submit_2003_CloudSEK_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  await page.getByRole("button", { name: "Submit application" }).click();
  await page.waitForTimeout(20000);

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_2003_CloudSEK.png");
  await page.screenshot({ path: resultPath, fullPage: true });

  const validation = await page.evaluate(() =>
    Array.from(document.querySelectorAll("input, textarea, select, button"))
      .map((el, index) => ({
        index,
        tag: el.tagName,
        type: el.getAttribute("type"),
        name: el.getAttribute("name"),
        id: el.id,
        required: el.hasAttribute("required") || el.getAttribute("aria-required") === "true",
        disabled: el.disabled || el.getAttribute("aria-disabled") === "true",
        value: "value" in el ? String(el.value).slice(0, 160) : "",
        checked: "checked" in el ? el.checked : undefined,
        valid: typeof el.checkValidity === "function" ? el.checkValidity() : undefined,
        validationMessage: typeof el.validationMessage === "string" ? el.validationMessage : "",
        visible: !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length),
      }))
      .filter((item) => item.visible || item.required || item.validationMessage || item.disabled)
  );

  const submitted =
    /thank you for applying|thanks for applying|application submitted|your application has been submitted|we received your application|we have received your application/i.test(resultText) ||
    /\/confirmation|\/thanks|\/submitted/i.test(page.url());
  const blocked =
    /verification|security code|verify|captcha|required|could not|couldn't|error|enter the code|email/i.test(resultText) &&
    !submitted;

  const outcome = {
    url: page.url(),
    title: await page.title(),
    resultTextStart: resultText.slice(0, 2500),
    resultTextEnd: resultText.slice(-2500),
    preSubmitPath,
    resultPath,
    responseLog,
    validation,
    submitted,
    blocked,
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_2003.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
