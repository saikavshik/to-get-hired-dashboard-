const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://job-boards.greenhouse.io/anthropic/jobs/5166398008";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Anthropic__Startup_Partnerships_-_India");

const whyAnthropic =
  "Anthropic is where my AI/ML background, founder-led GTM experience, and operator mindset intersect. I have built practical LLM workflows, startup-style growth systems, CRM/research automations, and performance marketing loops while working with real businesses. This role is compelling because it requires a builder who can understand technical founders, map ecosystems, run experiments, build dashboards, and turn Claude adoption into a repeatable GTM motion for India.";

const dashboardAnswer =
  "For a real estate GTM sprint, I built a funnel reporting dashboard using campaign exports, CRM lead stages, spreadsheet modeling, and GA4/GTM signals. It answered which audience, creative, and follow-up path produced qualified site visits rather than just cheap leads. The analysis showed wasted spend in broad lead-gen segments and stronger conversion from sharper local intent audiences, so we reallocated budget, tightened follow-up, and improved CPL by 54% while influencing Rs. 2.75 Cr+ pipeline in 14 days. I have also built research automation sheets for company mapping and GTM prioritization.";

const startupAnswer =
  "Sarvam AI - India-first AI infrastructure and language models; strong fit for Claude ecosystem collaboration and developer enablement.\nKrutrim - large-scale Indian AI platform ambition with broad developer and enterprise potential.\nObserve.AI - AI-native revenue/customer conversation platform with clear GTM, workflow, and enterprise adoption use cases.";

async function fillInput(page, selector, value) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().click({ force: true });
  await page.keyboard.press("Control+A");
  await page.keyboard.type(value);
  return true;
}

async function chooseCombo(page, selector, value) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().click({ force: true });
  await page.keyboard.press("Control+A").catch(() => {});
  await page.keyboard.type(value);
  await page.waitForTimeout(500);
  await page.keyboard.press("Enter");
  await page.waitForTimeout(500);
  return true;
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
    if (/greenhouse|job-boards|application|candidate|submit/i.test(responseUrl)) {
      responseLog.push({ url: responseUrl, status: response.status() });
    }
  });

  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.waitForTimeout(2500);

  await fillInput(page, "#first_name", "V Sai");
  await fillInput(page, "#last_name", "Kavshik");
  await fillInput(page, "#email", "vsaikavshik2004@gmail.com");
  await chooseCombo(page, "#country", "India");
  await fillInput(page, "#phone", "+91 78928 48358");
  await page.locator("#resume").setInputFiles(cvPath);
  await page.waitForTimeout(3500);

  await fillInput(page, "#question_15474521008", "V Sai Kavshik");
  await fillInput(page, "#question_15474522008", "https://qdprints.com");
  await fillInput(page, "#question_15474523008", "https://www.linkedin.com/in/v-s-kavshik");
  await chooseCombo(page, "#question_15474524008", "Yes");
  await chooseCombo(page, "#question_15474525008", "Yes");
  await fillInput(page, "#question_15474526008", "Immediately after graduation in 2026, or earlier for internship/contract-to-full-time if available.");
  await fillInput(page, "#question_15474527008", "I am completing B.Tech CSE-AIML in 2026 and can align start date to Anthropic's hiring timeline.");
  await chooseCombo(page, "#question_15474528008", "No");
  await chooseCombo(page, "#question_15474529008", "No");
  await fillInput(page, "#question_15474530008", whyAnthropic);
  await chooseCombo(page, "#question_15474531008", "Yes");
  await chooseCombo(page, "#question_15474532008", "Acknowledge/Confirm");
  await fillInput(page, "#question_15474576008", dashboardAnswer);
  await fillInput(page, "#question_15474577008", startupAnswer);

  const preSubmitPath = path.join(evidenceDir, "pre_submit_4005_Anthropic_Startup_Partnerships_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  const submitButton = page.getByRole("button", { name: "Submit application" });
  const submitEnabled = await submitButton.isEnabled().catch(() => false);
  if (submitEnabled) {
    await submitButton.click();
    await page.waitForTimeout(20000);
  } else {
    await page.waitForTimeout(20000);
    if (await submitButton.isEnabled().catch(() => false)) {
      await submitButton.click();
      await page.waitForTimeout(20000);
    }
  }

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_4005_Anthropic_Startup_Partnerships.png");
  await page.screenshot({ path: resultPath, fullPage: true });

  const validation = await page.evaluate(() =>
    Array.from(document.querySelectorAll("input, textarea, select, button"))
      .map((el, index) => ({
        index,
        tag: el.tagName,
        type: el.getAttribute("type"),
        id: el.id,
        required: el.hasAttribute("required") || el.getAttribute("aria-required") === "true",
        value: "value" in el ? String(el.value).slice(0, 180) : "",
        checked: "checked" in el ? el.checked : undefined,
        valid: typeof el.checkValidity === "function" ? el.checkValidity() : undefined,
        validationMessage: typeof el.validationMessage === "string" ? el.validationMessage : "",
        visible: !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length),
      }))
      .filter((item) => item.visible || item.required || item.validationMessage)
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
    blocked: blocked || !submitted,
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_4005.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
