const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.ashbyhq.com/elevenlabs/b92059ea-d71f-4eef-a184-8510265752fb";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "ElevenLabs__RevOps_Systems_Analyst");

const excitedAnswer = `ElevenLabs stands out because it is turning AI from a novelty into real products used by creators, developers, and enterprise teams. This role is especially exciting because it sits inside the revenue operating system: Salesforce, automations, data pipelines, AI tooling, and the GTM processes that help a fast-moving AI company scale. My strongest work has been in AI GTM operations, CRM workflows, research automation, and performance-driven funnel tracking. I want to work in a team where AI-first execution is not a slogan, but the way the company operates.`;

const hardProblemAnswer = `One hard problem I worked on was turning disconnected growth activity into a measurable operating system. Leads, campaign sources, follow-up status, CRM fields, and reporting were not clean enough for the team to know which channels were producing qualified conversations. I rebuilt the process around source tracking, lead stages, owner discipline, GA4/GTM inputs, CRM fields, and AI-assisted research summaries. The difficult part was making it usable for business users while preserving attribution quality and decision value. That project taught me to trace a field from origin to downstream reporting, anticipate broken handoffs, and design workflows that sales and marketing teams can actually maintain.`;

const achievementAnswer = `I am most proud of helping turn a small acquisition test into a serious pipeline engine for Indium Group. I worked across audience research, campaign setup, funnel tracking, CRM visibility, lead qualification, and reporting. The result was 150+ leads from a Rs. 40,000 test budget, a 54% CPL reduction, 51% sales-ready leads, 27 site visits, and Rs. 2.75Cr+ pipeline influenced in 14 days. The outcome mattered because it was not just a campaign result; it showed that a structured GTM operating system could convert limited spend into measurable pipeline.`;
const hardAndAchievementAnswer = `${hardProblemAnswer}\n\nRecent achievement: ${achievementAnswer}`;

async function fill(page, selector, value) {
  const loc = page.locator(selector).first();
  await loc.waitFor({ state: "visible" });
  await loc.fill(value);
}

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
    if (/ashby|application|form|candidate|submit/i.test(responseUrl)) {
      responseLog.push({ url: responseUrl, status: response.status() });
    }
  });

  await page.goto(url, { waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "Apply for this Job" }).click();
  await page.locator("#_systemfield_name").waitFor({ state: "visible" });

  await fill(page, "#_systemfield_name", "V Sai Kavshik");
  await fill(page, "#_systemfield_email", "vsaikavshik2004@gmail.com");
  const country = page.locator('input[placeholder="Start typing..."]').first();
  await country.fill("India");
  await page.waitForTimeout(1000);
  await country.press("ArrowDown");
  await country.press("Enter");
  await page.waitForTimeout(1000);

  await page.locator("#_systemfield_resume").setInputFiles(cvPath);
  await page.waitForTimeout(12000);
  await fill(page, 'input[name="074cc7e6-c220-470a-89fc-e1065dedf902"]', "https://www.linkedin.com/in/v-s-kavshik");

  await page.getByText("LinkedIn", { exact: true }).click();
  await page.locator('textarea[name="033bb264-5d92-4027-8bb6-f2ea09585436"]').fill("");
  await page.locator('textarea[name="fb09524d-54c8-4e17-96f0-fdb7ebad942e"]').fill(excitedAnswer);
  await page.locator('textarea[name="1a525ee4-2c70-4e0c-99ad-52f6169b8333"]').fill(hardAndAchievementAnswer);

  const preSubmitPath = path.join(evidenceDir, "pre_submit_SR285197_ElevenLabs_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  const submitButton = page.getByRole("button", { name: "Submit Application" });
  await submitButton.scrollIntoViewIfNeeded();
  await submitButton.focus();
  await page.keyboard.press("Enter");
  await page.waitForTimeout(3000);
  if (!responseLog.some((entry) => /ApiSubmit|submit/i.test(entry.url))) {
    await page.keyboard.press("Space");
  }
  await page.waitForTimeout(30000);

  const resultText = await page.locator("body").innerText();
  const validation = await page.evaluate(() => Array.from(document.querySelectorAll("input, textarea, select, button")).map((el, index) => ({
    index,
    tag: el.tagName,
    type: el.getAttribute("type"),
    name: el.getAttribute("name"),
    id: el.id,
    required: el.hasAttribute("required") || el.getAttribute("aria-required") === "true",
    disabled: el.disabled || el.getAttribute("aria-disabled") === "true",
    value: "value" in el ? String(el.value).slice(0, 120) : "",
    checked: "checked" in el ? el.checked : undefined,
    valid: typeof el.checkValidity === "function" ? el.checkValidity() : undefined,
    validationMessage: typeof el.validationMessage === "string" ? el.validationMessage : "",
    text: el.innerText ? el.innerText.slice(0, 80) : "",
    visible: !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length),
  })).filter((item) => item.visible || item.required || item.validationMessage || item.disabled));
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_SR285197_ElevenLabs.png");
  await page.screenshot({ path: resultPath, fullPage: true });

  const outcome = {
    url: page.url(),
    title: await page.title(),
    resultTextStart: resultText.slice(0, 2000),
    resultTextEnd: resultText.slice(-2000),
    preSubmitPath,
    resultPath,
    validation,
    responseLog,
    submitted: /thank|received|success|application submitted|thanks for applying/i.test(resultText),
    blocked: /captcha|verification|security code|verify|error|required|could not|couldn't|flagged|spam/i.test(resultText) && !/thank|received|success|application submitted|thanks for applying/i.test(resultText),
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_SR285197.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
