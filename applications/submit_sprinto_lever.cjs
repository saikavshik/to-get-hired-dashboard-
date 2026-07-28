const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.lever.co/Sprinto/1f125470-f45b-408e-8368-038d51b82388/apply";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Sprinto__Performance_Marketing_Specialist");

const answers = {
  focus:
    "My current work focuses on AI GTM, growth operations, performance marketing, CRM automation, research automation, and funnel tracking for founder-led and consulting projects across real estate, education, SaaS, food, and merchandise businesses.",
  kpis:
    "1. Qualified pipeline influenced: Rs. 2.75Cr+ pipeline from a Rs. 40,000 test budget. 2. Lead efficiency: 54% CPL reduction versus the previous benchmark. 3. Funnel conversion quality: 51% sales-ready leads and 27 qualified site visits in 14 days.",
  problem:
    "I contributed to solving a disconnected GTM tracking problem where campaigns, lead quality, CRM stages, and follow-up were not clean enough to guide decisions. My role was to rebuild campaign tracking, define lead stages, improve reporting, and use research automation to make targeting and follow-up more consistent. The result was 150+ leads, 27 qualified site visits, and Rs. 2.75Cr+ pipeline influenced in 14 days.",
};

async function clickChoice(page, text) {
  const label = page.locator("label", { hasText: text });
  const count = await label.count();
  if (count === 0) throw new Error(`Choice not found: ${text}`);
  await label.first().click({ force: true });
}

async function fillByLabel(page, label, value) {
  const field = page.getByLabel(label, { exact: false });
  await field.fill(value);
}

async function fillTextareas(page) {
  const areas = page.locator("textarea");
  const count = await areas.count();
  if (count < 3) throw new Error(`Expected at least 3 textareas, found ${count}`);
  await areas.nth(0).fill(answers.focus);
  await areas.nth(1).fill(answers.kpis);
  await areas.nth(2).fill(answers.problem);
  if (count > 3) {
    await areas.nth(3).fill("https://qdprints.com | https://qdnco.com");
  }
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
    if (/lever|apply|candidate|posting/i.test(responseUrl)) {
      responseLog.push({ url: responseUrl, status: response.status() });
    }
  });

  await page.goto(url, { waitUntil: "domcontentloaded" });
  await page.locator('input[type="file"]').setInputFiles(cvPath);

  await fillByLabel(page, "Full name", "V Sai Kavshik");
  await fillByLabel(page, "Email", "vsaikavshik2004@gmail.com");
  await fillByLabel(page, "Phone", "+91 78928 48358");
  await fillByLabel(page, "Current location", "Bangalore, India");
  await fillByLabel(page, "Current company", "QD & Co / Marga Consultancy");

  await clickChoice(page, "Yes, through platforms like LinkedIn, Twitter, etc");
  await clickChoice(page, "No, this is my first application");
  await clickChoice(page, "SaaS B2B");
  await clickChoice(page, "Consulting");
  await clickChoice(page, "10–100 employees");
  await clickChoice(page, "0–2 years");
  await clickChoice(page, "Individual contributor");
  await clickChoice(page, "1–2 years");
  await clickChoice(page, "Remote");

  await fillTextareas(page);
  await clickChoice(page, "Alignment with company values and role");
  await page
    .locator('input[name="cards[54f317af-4ff8-42a7-b760-3bfa09ad950d][field12]"]')
    .fill("https://www.linkedin.com/in/v-s-kavshik");

  await page.locator("select").first().selectOption({ label: "Less than 5 LPA" });
  await page
    .locator('input[name="cards[8de27a8b-5a62-44e7-924c-288ec0e4dced][field1]"]')
    .fill("0 LPA fixed; student/founder-led project income");
  await page
    .locator('input[name="cards[8de27a8b-5a62-44e7-924c-288ec0e4dced][field2]"]')
    .fill("0 LPA fixed; project and founder income variable");
  await page
    .locator('input[name="cards[8de27a8b-5a62-44e7-924c-288ec0e4dced][field3]"]')
    .fill("18 LPA");
  await clickChoice(page, "0-15");

  const preSubmitPath = path.join(evidenceDir, "pre_submit_SR272798_Sprinto_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  await page.getByRole("button", { name: "Submit application" }).click();
  await page.waitForTimeout(12000);

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_SR272798_Sprinto.png");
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
    /thank you for applying|thanks for applying|application submitted|your application has been submitted|we received your application/i.test(resultText) ||
    /\/apply\/thanks|\/thanks/i.test(page.url());
  const blocked =
    /captcha|verification|security code|verify|error|required|could not|couldn't|flagged|spam/i.test(resultText) &&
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
  fs.writeFileSync(path.join(evidenceDir, "submission_result_SR272798.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
