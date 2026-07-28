const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://job-boards.greenhouse.io/shubhashrayhousingcareers/jobs/4686330005";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const coverLetterPath = path.join(
  root,
  "Cover Letter and Customized Cover Letters",
  "2005_Shubhashray_Housing_India_AI_Native_Marketing_Lead.pdf"
);
const evidenceDir = path.join(
  root,
  "Job portal applications",
  "Shubhashray_Housing_India__AI_Native_Marketing_Lead"
);

const additionalDetails =
  "I am strongest where this role needs a hands-on AI-native operator: paid media, funnel conversion, CRM journeys, reporting, creative testing, and research automation. In a real estate campaign, I helped generate 150+ leads from a Rs. 40,000 test budget, reduce CPL by 54%, and influence Rs. 2.75 Cr+ pipeline in 14 days. I can bring the same practical, truth-based, low-waste marketing approach to Shubhashray.";

async function fillInput(page, selector, value) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().click({ force: true });
  await page.keyboard.press("Control+A");
  await page.keyboard.type(value);
  return true;
}

async function chooseCombo(page, selector, preferred) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().click({ force: true });
  await page.keyboard.press("Control+A").catch(() => {});
  await page.keyboard.type(preferred);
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
  if (fs.existsSync(coverLetterPath)) {
    await page.locator("#cover_letter").setInputFiles(coverLetterPath);
  }
  await page.waitForTimeout(3500);

  await fillInput(page, "#question_8623162005", "Bangalore, India");
  await fillInput(page, "#question_8623163005", "21");
  await fillInput(page, "#question_8623164005", "Available on request");
  await fillInput(page, "#question_8623165005", "Available on request");
  await fillInput(page, "#question_8623166005", "Science / Computer Science");
  await fillInput(page, "#question_8623167005", "B.Tech Computer Science Engineering, AI/ML Specialization");
  await fillInput(page, "#question_8623168005", "2026");
  await fillInput(page, "#question_8623169005", "Available on request");
  await fillInput(page, "#question_8623170005", "Not applicable");
  await fillInput(page, "#question_8623171005", "Not applicable");
  await fillInput(
    page,
    "#question_8623172005",
    "Built AI/GTM projects during B.Tech, including LLM workflow automation, campaign reporting systems, and founder-led growth systems."
  );
  await fillInput(
    page,
    "#question_8623173005",
    "Google Ads/GA4/AI marketing certification preparation in progress; hands-on AI, CRM, and performance marketing project experience."
  );
  await fillInput(
    page,
    "#question_8623174005",
    "Founder-led business execution: 500+ clients served through QD Prints; Rs. 2.75 Cr+ real estate pipeline influenced through performance marketing work."
  );
  await fillInput(page, "#question_8623175005", "0-2 years");
  await chooseCombo(page, "#question_8623176005", "Self-employed");
  await fillInput(page, "#question_8623177005", "0 LPA fixed; founder-led project/consulting income");
  await fillInput(page, "#question_8623178005", "18 LPA, negotiable based on role scope");
  await chooseCombo(page, "#question_8623179005", "Immediate");
  await chooseCombo(page, "#question_8623180005", "Yes");
  await fillInput(page, "#question_8623181005", additionalDetails);

  const preSubmitPath = path.join(
    evidenceDir,
    "pre_submit_2005_Shubhashray_AI_Native_Marketing_Lead_ready.png"
  );
  await page.screenshot({ path: preSubmitPath, fullPage: true });

  await page.getByRole("button", { name: "Submit application" }).click();
  await page.waitForTimeout(20000);

  const resultText = await page.locator("body").innerText();
  const resultPath = path.join(
    evidenceDir,
    "submitted_or_blocked_2005_Shubhashray_AI_Native_Marketing_Lead.png"
  );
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
    blocked,
  };
  fs.writeFileSync(
    path.join(evidenceDir, "submission_result_2005.json"),
    JSON.stringify(outcome, null, 2)
  );
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
