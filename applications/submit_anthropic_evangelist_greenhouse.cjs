const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://job-boards.greenhouse.io/anthropic/jobs/5116927008";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Anthropic__Applied_AI_Claude_Evangelist__Startups");

const whyAnthropic =
  "Anthropic is the AI company I most associate with serious builders: technically ambitious, safety-aware, and focused on real usefulness. My background combines AI/ML coursework, hands-on LLM workflow building, founder-led GTM, performance marketing, CRM systems, and research automation. I have built practical AI assistants and automation workflows, and I enjoy translating technical capability into use cases that operators, founders, and growth teams can actually adopt. This role is compelling because it blends live technical enablement, startup ecosystem work, and GTM execution. I would bring an early-career builder's pace, comfort with ambiguity, and direct experience turning business problems into demos, workflows, dashboards, and adoption loops.";

const additionalInfo =
  "I am earlier-career than the listed seniority, but I have hands-on founder/operator experience, AI workflow building experience, and direct GTM execution across real businesses. I am strongest in builder-facing research, practical demos, CRM/workflow automation, and translating AI capabilities into measurable GTM experiments.";

const videoNote =
  "I do not currently have a public conference/podcast/workshop video link available. I can provide a live Claude/API demo, recorded walkthrough, or startup-focused technical workshop sample on request.";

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

  await fillInput(page, "#question_14988964008", "V Sai Kavshik");
  await fillInput(page, "#question_14988965008", "https://qdprints.com");
  await chooseCombo(page, "#question_14988966008", "Yes");
  await fillInput(page, "#question_14988967008", "Immediately after graduation in 2026, or earlier for internship/contract-to-full-time if available.");
  await fillInput(page, "#question_14988968008", "I am completing B.Tech CSE-AIML in 2026 and can align start date to Anthropic's hiring timeline.");
  await chooseCombo(page, "#question_14988969008", "Yes");
  await fillInput(page, "#question_14988970008", whyAnthropic);
  await chooseCombo(page, "#question_14988971008", "Yes");
  await chooseCombo(page, "#question_14988972008", "Yes");
  await fillInput(page, "#question_14988973008", additionalInfo);
  await fillInput(page, "#question_14988974008", "https://www.linkedin.com/in/v-s-kavshik");
  await chooseCombo(page, "#question_14988975008", "Yes");
  await fillInput(page, "#question_14988976008", "relocating");
  await chooseCombo(page, "#question_14988977008", "No");
  await fillInput(page, "#question_16010005008", videoNote);

  await chooseCombo(page, "#gender", "I don't wish to answer");
  await chooseCombo(page, "#hispanic_ethnicity", "No");
  await chooseCombo(page, "#veteran_status", "I don't wish to answer");
  await chooseCombo(page, "#disability_status", "I don't wish to answer");

  const preSubmitPath = path.join(evidenceDir, "pre_submit_5001_Anthropic_Applied_AI_Evangelist_ready.png");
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
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_5001_Anthropic_Applied_AI_Evangelist.png");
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
  fs.writeFileSync(path.join(evidenceDir, "submission_result_5001.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
