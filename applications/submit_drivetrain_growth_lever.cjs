const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.lever.co/drivetrain/83c03c6e-ab58-4760-b5eb-152ad46c7dee/apply";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Drivetrain__Associate_-_Growth_Marketing");

async function fillByLabel(page, label, value) {
  const field = page.getByLabel(label, { exact: false });
  await field.fill(value);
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
  await fillByLabel(page, "LinkedIn URL", "https://www.linkedin.com/in/v-s-kavshik");

  const preSubmitPath = path.join(evidenceDir, "pre_submit_2001_Drivetrain_Growth_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  await page.getByRole("button", { name: "Submit application" }).click();
  await page.waitForTimeout(12000);

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_2001_Drivetrain_Growth.png");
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
    /captcha|verification|security code|verify|error|required|could not|couldn't|flagged|spam|drag the element/i.test(resultText) &&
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
  fs.writeFileSync(path.join(evidenceDir, "submission_result_2001.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
