const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.ashbyhq.com/openai/edcd9e30-f517-4810-b0e0-8e76d31b7d8e/application";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "OpenAI__Developer_Marketing_Lead_India");

const additionalInfo = `I am applying because this role sits exactly at the intersection I am building toward: AI developer adoption, India GTM, startup ecosystems, technical storytelling, and measurable growth operations. I am earlier-career than the stated seniority, so I want to be direct about that. My strength is hands-on execution: I have built AI workflows with OpenAI/Anthropic/Gemini APIs, created research automation systems for market and account intelligence, run CRM and funnel reporting, and supported GTM experiments that produced Rs. 2.75Cr+ pipeline from a Rs. 40,000 test budget. I can contribute to developer and startup programs through research, community mapping, launch support, content operations, event workflows, analytics, and fast AI-native execution for India-focused builder adoption.`;

async function clickButtonForQuestion(page, questionText, answerText) {
  const clicked = await page.evaluate(({ questionText, answerText }) => {
    const normalize = (text) => (text || "").replace(/\s+/g, " ").trim();
    const buttons = Array.from(document.querySelectorAll("button")).filter(
      (button) => normalize(button.textContent) === answerText
    );
    for (const button of buttons) {
      let node = button.parentElement;
      for (let depth = 0; node && depth < 8; depth += 1, node = node.parentElement) {
        if (normalize(node.textContent).includes(questionText)) {
          button.click();
          return true;
        }
      }
    }
    return false;
  }, { questionText, answerText });
  if (!clicked) {
    throw new Error(`Could not click ${answerText} for question: ${questionText}`);
  }
  await page.waitForTimeout(500);
}

async function selectLocation(page) {
  const loc = page.locator('input[placeholder="Start typing..."]').first();
  await loc.fill("Bengaluru, Karnataka, India");
  await page.waitForTimeout(1000);
  await loc.press("ArrowDown");
  await loc.press("Enter");
  await page.waitForTimeout(1000);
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
    if (/ashby|application|form|candidate|submit|recaptcha/i.test(responseUrl)) {
      responseLog.push({ url: responseUrl, status: response.status() });
    }
  });

  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.locator("#_systemfield_name").waitFor({ state: "visible" });

  await page.locator("#_systemfield_name").fill("V Sai Kavshik");
  await page.locator('input[name="c1829b67-c6a2-4dc2-87f9-df5932a9d45c"]').fill("V Sai Kavshik");
  await page.locator("#_systemfield_email").fill("vsaikavshik2004@gmail.com");
  await page.locator("#_systemfield_resume").setInputFiles(cvPath);
  await page.waitForTimeout(12000);
  await page.locator('input[type="tel"]').fill("+91 78928 48358");
  await selectLocation(page);
  await page.locator('input[placeholder="Pick date..."]').fill("08/01/2026");

  await clickButtonForQuestion(page, "Are you authorized to work in the country where the job is located?", "Yes");
  await clickButtonForQuestion(page, "Are you able to work from a local office three days per week?", "Yes");
  await clickButtonForQuestion(page, "Will you now or in the future require sponsorship for employment visa status in this country?", "No");

  await page.locator('textarea[name="b97b4d2c-e2ad-44a1-92a6-c54319232f66"]').fill(additionalInfo);
  await page.locator('input[name="I confirm I have read the above."]').check({ force: true });

  const preSubmitPath = path.join(evidenceDir, "pre_submit_4004_OpenAI_Developer_Marketing_Lead_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  const submitButton = page.getByRole("button", { name: "Submit Application" });
  await submitButton.scrollIntoViewIfNeeded();
  await submitButton.click();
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
    value: "value" in el ? String(el.value).slice(0, 160) : "",
    checked: "checked" in el ? el.checked : undefined,
    valid: typeof el.checkValidity === "function" ? el.checkValidity() : undefined,
    validationMessage: typeof el.validationMessage === "string" ? el.validationMessage : "",
    text: el.innerText ? el.innerText.slice(0, 120) : "",
    visible: !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length),
  })).filter((item) => item.visible || item.required || item.validationMessage || item.disabled));
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_4004_OpenAI_Developer_Marketing_Lead.png");
  await page.screenshot({ path: resultPath, fullPage: true });

  const outcome = {
    url: page.url(),
    title: await page.title(),
    resultTextStart: resultText.slice(0, 2500),
    resultTextEnd: resultText.slice(-2500),
    preSubmitPath,
    resultPath,
    validation,
    responseLog,
    submitted: /thank|received|success|application submitted|thanks for applying/i.test(resultText),
    blocked: /captcha|verification|security code|verify|error|required|could not|couldn't|flagged|spam|application limits/i.test(resultText) && !/thank|received|success|application submitted|thanks for applying/i.test(resultText),
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_4004.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
