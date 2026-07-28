const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://job-boards.greenhouse.io/scopely/jobs/5141567008";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Scopely__APAC_Marketing_Operations_Manager");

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

  await fillInput(page, "#question_15233105008", "Kavshik");
  await fillInput(page, "#question_15233106008", "V Sai");
  await fillInput(page, "#question_15233107008", "India");
  await fillInput(page, "#question_15233108008", "Bangalore");
  await fillInput(page, "#question_15233109008", "Karnataka");
  await fillInput(page, "#question_15233110008", "https://www.linkedin.com/in/v-s-kavshik");
  await fillInput(page, "#question_15233111008", "https://qdprints.com");
  await chooseCombo(page, "#question_15233112008", "No");
  await chooseCombo(page, "#question_15233113008\\[\\]", "No");
  await fillInput(page, "#question_15233114008", "Not applicable");
  await chooseCombo(page, "#question_15233115008", "No");
  await chooseCombo(page, "#question_15233116008", "Careers site");

  const preSubmitPath = path.join(evidenceDir, "pre_submit_2004_Scopely_APAC_Marketing_Operations_ready.png");
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  const submitButton = page.getByRole("button", { name: "Submit application" });
  const submitEnabled = await submitButton.isEnabled().catch(() => false);
  if (submitEnabled) {
    await submitButton.click();
    await page.waitForTimeout(20000);
  } else {
    await page.waitForTimeout(20000);
    const submitEnabledAfterWait = await submitButton.isEnabled().catch(() => false);
    if (submitEnabledAfterWait) {
      await submitButton.click();
      await page.waitForTimeout(20000);
    }
  }

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_2004_Scopely_APAC_Marketing_Operations.png");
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

  const finalSubmitEnabled = await submitButton.isEnabled().catch(() => false);
  const outcome = {
    url: page.url(),
    title: await page.title(),
    resultTextStart: resultText.slice(0, 2500),
    resultTextEnd: resultText.slice(-2500),
    preSubmitPath,
    resultPath,
    responseLog,
    validation,
    submitEnabledBeforeClick: submitEnabled,
    submitEnabledAfterWait: finalSubmitEnabled,
    submitted,
    blocked: blocked || !submitted,
  };
  fs.writeFileSync(path.join(evidenceDir, "submission_result_2004.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
