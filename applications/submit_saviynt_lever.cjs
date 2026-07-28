const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.lever.co/saviynt/9e5cc5ac-a75c-491b-bd36-da4c61646d16/apply";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Saviynt__AI_Program_Manager_-_Customer_Experience");

async function fill(page, selector, value) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().click({ force: true });
  await page.keyboard.press("Control+A");
  await page.keyboard.type(value);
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
    if (/lever|apply|captcha|candidate|resume|posting/i.test(responseUrl)) {
      responseLog.push({ url: responseUrl, status: response.status() });
    }
  });

  await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
  await page.waitForTimeout(2500);

  await page.getByText("accept", { exact: true }).click({ timeout: 5000 }).catch(() => {});
  await page.locator("#resume-upload-input").setInputFiles(cvPath);
  await page.waitForTimeout(3000);

  await fill(page, 'input[name="name"]', "V Sai Kavshik");
  await page.locator("#useNameOnlyPronounsOption").check({ force: true }).catch(() => {});
  await fill(page, 'input[name="email"]', "vsaikavshik2004@gmail.com");
  await fill(page, 'input[name="phone"]', "+91 78928 48358");
  await fill(page, "#location-input", "Bengaluru, Karnataka, India");
  await fill(page, 'input[name="org"]', "QD & Co / Marga Consultancy");
  await fill(page, 'input[name="urls[LinkedIn]"]', "https://www.linkedin.com/in/v-s-kavshik");
  await fill(page, 'input[name="urls[Portfolio]"]', "https://qdprints.com");
  await fill(page, 'input[name="urls[Other]"]', "https://qdnco.com");

  const preSubmitPath = path.join(evidenceDir, "pre_submit_2006_Saviynt_AI_Program_Manager_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  const submit = page.locator("#btn-submit");
  const submitEnabled = await submit.isEnabled().catch(() => false);
  let submitClickError = null;
  if (submitEnabled) {
    try {
      await submit.click({ timeout: 10000 });
      await page.waitForTimeout(20000);
    } catch (error) {
      submitClickError = error.message;
      await page.waitForTimeout(3000);
    }
  }

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_2006_Saviynt_AI_Program_Manager.png");
  await page.screenshot({ path: resultPath, fullPage: true });

  const validation = await page.evaluate(() =>
    Array.from(document.querySelectorAll("input, textarea, select, button"))
      .map((el, index) => ({
        index,
        tag: el.tagName,
        type: el.getAttribute("type"),
        id: el.id,
        name: el.getAttribute("name"),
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
    /\/thanks|\/submitted|\/success/i.test(page.url());
  const blocked =
    /captcha|hcaptcha|verification|verify|challenge|required|error|could not|couldn't/i.test(resultText) &&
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
    submitEnabled,
    submitClickError,
    submitted,
    blocked: blocked || !submitted,
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_2006.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
