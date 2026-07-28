const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const root = "C:\\Users\\USER\\OneDrive\\Desktop\\VS Code Files\\To Get Hired";
const url = "https://jobs.lever.co/mindtickle/059d83fe-6ad4-48da-ac4f-a3ddc446a80e/apply";
const cvPath = path.join(root, "Latest VSaiKavshik_ATS_Polished_CV.pdf");
const evidenceDir = path.join(root, "Job portal applications", "Mindtickle__Senior_Field_Marketing_Associate");
const card = "cards[a43c50cd-d227-41b9-9a24-99bb52d7e4da]";

async function fill(page, selector, value) {
  const loc = page.locator(selector);
  if ((await loc.count()) === 0) return false;
  await loc.first().fill(value, { force: true });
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
  await page.getByText("dismiss", { exact: true }).click({ timeout: 5000 }).catch(() => {});

  await page.locator("#resume-upload-input").setInputFiles(cvPath);
  await page.waitForTimeout(3000);

  await fill(page, 'input[name="name"]', "V Sai Kavshik");
  await fill(page, 'input[name="email"]', "vsaikavshik2004@gmail.com");
  await fill(page, 'input[name="phone"]', "+91 78928 48358");
  await fill(page, "#location-input", "Bengaluru, Karnataka, India");
  await fill(page, 'input[name="org"]', "QD & Co / Marga Consultancy");
  await fill(page, 'input[name="urls[LinkedIn]"]', "https://www.linkedin.com/in/v-s-kavshik");
  await fill(page, 'input[name="urls[Portfolio]"]', "https://qdprints.com");
  await fill(page, 'input[name="urls[Other]"]', "https://qdnco.com");

  await fill(page, `input[name="${card}[field0]"]`, "Bengaluru, India. Open to remote collaboration and occasional US travel if sponsored/scheduled by the company.");
  await fill(page, `input[name="${card}[field1]"]`, "USD 80,000-90,000 aligns with the stated range.");
  await fill(page, `input[name="${card}[field2]"]`, "Immediate / 0-15 days, subject to graduation timeline and onboarding requirements.");
  await fill(page, `input[name="${card}[field3]"]`, "Immediately after selection/onboarding, with flexibility around 2026 graduation formalities.");
  await fill(page, `input[name="${card}[field4]"]`, "0-2 years direct marketing execution; founder-led GTM and consulting work since 2023.");
  await fill(page, `textarea[name="${card}[field5]"]`, "0-1 years directly supporting US/North America-style programs; strongest experience is India-based GTM, SaaS/education/real-estate marketing, remote collaboration, reporting, and cross-time-zone execution discipline.");
  await fill(page, `textarea[name="${card}[field6]"]`, "HubSpot CRM, Zoho CRM, Google Sheets/Looker-style dashboards, GA4, GTM, Meta Ads, Google Ads, LinkedIn Ads, WhatsApp Business API, n8n/Zapier/Make, Semrush, Ahrefs, Canva/Figma, and AI-assisted research/reporting workflows.");
  await fill(page, `textarea[name="${card}[field7]"]`, "I have worked with distributed founders, consultants, vendors, and client teams where clear documentation, async updates, CRM hygiene, and concise reporting mattered. I am comfortable aligning tasks across time zones, preparing weekly performance summaries, and converting campaign or event inputs into follow-up lists, reports, and next actions.");
  await fill(page, `input[name="${card}[field8]"]`, "Yes, the stated USD 80,000-90,000 range aligns.");
  await fill(page, `textarea[name="${card}[field9]"]`, "I bring hands-on growth execution, CRM and reporting discipline, research automation, and AI workflow experience. I am earlier-career than a typical senior associate, but I have built real funnels, managed performance marketing workflows, and can support field marketing operations with strong ownership and clean execution.");

  await page.locator('input[name="consent[marketing]"]').uncheck({ force: true }).catch(() => {});

  const preSubmitPath = path.join(evidenceDir, "pre_submit_2007_Mindtickle_Senior_Field_Marketing_ready.png");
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
  const resultPath = path.join(evidenceDir, "submitted_or_blocked_2007_Mindtickle_Senior_Field_Marketing.png");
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
  fs.writeFileSync(path.join(evidenceDir, "submission_result_2007.json"), JSON.stringify(outcome, null, 2));
  console.log(JSON.stringify(outcome, null, 2));
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
