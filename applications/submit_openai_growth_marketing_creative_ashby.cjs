const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.ashbyhq.com/openai/02ee1352-9c8f-4efc-8127-d8f4eaed4474/application";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "OpenAI__Growth_Marketing_Creative_System_and_Optimization");

const additionalInfo = `I am applying because this role is directly aligned with how I work: performance marketing, creative testing systems, AI-assisted workflows, experimentation, CRM and funnel analytics, and fast iteration from insight to execution. I am earlier-career than the expected seniority, and I want to be transparent about that. My strongest evidence is hands-on GTM execution: I have worked across paid media, GA4/GTM tracking, CRM workflows, research automation, market/account intelligence, and AI workflow building with OpenAI/Anthropic/Gemini APIs. In one growth test, the operating system helped produce 150+ leads, 51% sales-ready leads, 27 site visits, and Rs. 2.75Cr+ pipeline from a Rs. 40,000 test budget. I can contribute to creative research, brief generation, performance analysis, learning loops, AI-assisted asset/workflow systems, and experimentation operations while scaling into larger ownership. I am open to relocation to the US if selected and would require appropriate work authorization support.`;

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
  await page.locator('input[name="09a328e0-8d57-4f88-86ab-688de1657b17"]').fill("V Sai Kavshik");
  await page.locator("#_systemfield_email").fill("vsaikavshik2004@gmail.com");
  await page.locator("#_systemfield_resume").setInputFiles(cvPath);
  await page.waitForTimeout(12000);
  await page.locator('input[type="tel"]').fill("+91 78928 48358");
  await selectLocation(page);
  await page.locator('input[placeholder="Pick date..."]').fill("08/01/2026");

  await clickButtonForQuestion(page, "Are you authorized to work in the country where the job is located?", "No");
  await clickButtonForQuestion(page, "Will you now or in the future require sponsorship for employment visa status in this country?", "Yes");
  await clickButtonForQuestion(page, "Are you able to work from our US office three days per week?", "Yes");

  await page.locator('textarea[name="f189fed2-624b-41a1-a76f-0c67a2611d1a"]').fill(additionalInfo);
  await page.locator('input[name^="I acknowledge that I have opened, read, and understood the Arbitration Agreement"]').check({ force: true });
  await page.locator('input[name="I confirm I have read the above."]').check({ force: true });

  const preSubmitPath = path.join(evidenceDir, "pre_submit_4002_OpenAI_Growth_Marketing_Creative_ready.png");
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
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_4002_OpenAI_Growth_Marketing_Creative.png");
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
  fs.writeFileSync(path.join(evidenceDir, "submission_result_4002.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
