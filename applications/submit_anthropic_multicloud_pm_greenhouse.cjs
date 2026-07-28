const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://job-boards.greenhouse.io/anthropic/jobs/5153924008";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Anthropic__Product_Manager_API_Growth");

const whyAnthropic =
  "Anthropic is the AI company where my interest in applied AI, developer adoption, GTM systems, and responsible product growth fits best. This role is especially compelling because it sits at the intersection of Claude platform growth, multi-cloud partnerships, enterprise developer experience, and product-led GTM. My background is earlier-career, but I have built LLM workflows, AI assistants, CRM/research automations, funnel dashboards, and founder-led GTM systems for real businesses. I would bring a practical operator lens: understand customer workflows, map integration pain points, turn insights into requirements, build repeatable GTM motions, and measure adoption.";

const additionalInfo =
  "I am a stretch candidate for a senior PM role, but I am applying because this is exactly the direction I am building toward: AI platform GTM, enterprise adoption, developer experience, cloud partnerships, and growth operations. My strongest proof points are hands-on AI workflow building, research automation, GTM execution, funnel analytics, and the ability to translate technical capability into customer-facing positioning and operating systems.";

async function fillInput(page, selector, value) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().scrollIntoViewIfNeeded().catch(() => {});
  await loc.first().click({ force: true });
  await page.keyboard.press("Control+A");
  await page.keyboard.type(value);
  await page.waitForTimeout(150);
  return true;
}

async function chooseCombo(page, selector, value) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().scrollIntoViewIfNeeded().catch(() => {});
  await loc.first().click({ force: true });
  await page.keyboard.press("Control+A").catch(() => {});
  await page.keyboard.type(value);
  await page.waitForTimeout(700);
  await page.keyboard.press("Enter");
  await page.waitForTimeout(700);
  return true;
}

async function chooseAny(page, selector, values) {
  for (const value of values) {
    await chooseCombo(page, selector, value);
    const current = await page.locator(selector).first().inputValue().catch(() => "");
    if (current && !/select/i.test(current)) return true;
  }
  return false;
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
    if (/greenhouse|job-boards|application|candidate|submit|verification/i.test(responseUrl)) {
      responseLog.push({ url: responseUrl, status: response.status() });
    }
  });

  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.waitForTimeout(3000);

  await fillInput(page, "#first_name", "V Sai");
  await fillInput(page, "#last_name", "Kavshik");
  await fillInput(page, "#email", "vsaikavshik2004@gmail.com");
  await chooseCombo(page, "#country", "India");
  await fillInput(page, "#phone", "+91 78928 48358");
  await page.locator("#resume").setInputFiles(cvPath);
  await page.waitForTimeout(3500);

  await fillInput(page, "#question_15356769008", "Open to the required office cadence and enterprise/customer-facing PM collaboration.");
  await fillInput(page, "#question_15356770008", "https://qdprints.com");
  await chooseCombo(page, "#question_15356771008", "Yes");
  await fillInput(page, "#question_15356772008", "Immediately after selection/onboarding, with flexibility around 2026 graduation formalities.");
  await fillInput(page, "#question_15356773008", "I am completing B.Tech CSE-AIML in 2026 and can align start date to Anthropic's hiring timeline.");
  await chooseAny(page, "#question_15356774008", ["Yes", "I agree", "Acknowledge", "Confirm"]);
  await fillInput(page, "#question_15356775008", whyAnthropic);
  await chooseCombo(page, "#question_15356776008", "Yes");
  await chooseCombo(page, "#question_15356777008", "Yes");
  await fillInput(page, "#question_15356778008", additionalInfo);
  await fillInput(page, "#question_15356779008", "https://www.linkedin.com/in/v-s-kavshik");
  await chooseCombo(page, "#question_15356780008", "Yes");
  await fillInput(page, "#question_15356781008", "relocating");
  await chooseCombo(page, "#question_15356782008", "No");

  await chooseAny(page, "#gender", ["I don't wish to answer", "Decline to self-identify"]);
  await chooseAny(page, "#hispanic_ethnicity", ["I don't wish to answer", "No"]);
  await chooseAny(page, "#veteran_status", ["I don't wish to answer", "I am not a protected veteran"]);
  await chooseAny(page, "#disability_status", ["I don't wish to answer", "No, I do not have a disability"]);

  const preSubmitPath = path.join(evidenceDir, "pre_submit_4007_Anthropic_MultiCloud_PM_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  const validationBeforeSubmit = await page.evaluate(() =>
    Array.from(document.querySelectorAll("input, textarea, select, button"))
      .map((el, index) => ({
        index,
        tag: el.tagName,
        type: el.getAttribute("type"),
        id: el.id,
        required: el.hasAttribute("required") || el.getAttribute("aria-required") === "true",
        value: "value" in el ? String(el.value).slice(0, 220) : "",
        checked: "checked" in el ? el.checked : undefined,
        valid: typeof el.checkValidity === "function" ? el.checkValidity() : undefined,
        validationMessage: typeof el.validationMessage === "string" ? el.validationMessage : "",
        visible: !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length),
      }))
      .filter((item) => item.visible || item.required || item.validationMessage)
  );

  const submitButton = page.getByRole("button", { name: "Submit application" });
  const submitEnabled = await submitButton.isEnabled().catch(() => false);
  let submitClickError = null;
  if (submitEnabled) {
    try {
      await submitButton.click();
      await page.waitForTimeout(22000);
    } catch (error) {
      submitClickError = error.message;
      await page.waitForTimeout(3000);
    }
  }

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_4007_Anthropic_MultiCloud_PM.png");
  await page.screenshot({ path: resultPath, fullPage: true });

  const validationAfterSubmit = await page.evaluate(() =>
    Array.from(document.querySelectorAll("input, textarea, select, button"))
      .map((el, index) => ({
        index,
        tag: el.tagName,
        type: el.getAttribute("type"),
        id: el.id,
        required: el.hasAttribute("required") || el.getAttribute("aria-required") === "true",
        value: "value" in el ? String(el.value).slice(0, 220) : "",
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
    validationBeforeSubmit,
    validationAfterSubmit,
    submitEnabled,
    submitClickError,
    submitted,
    blocked: blocked || !submitted,
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_4007.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
