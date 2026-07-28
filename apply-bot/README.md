# Apply Bot — Apply packets (default)

**Default mode:** discover roles → open a local packet page → you apply in **your** browser (no bot sign-in).

## Commands

From `To Get Hired` folder:

```cmd
cd /d "C:\Users\USER\OneDrive\Desktop\VS Code Files\To Get Hired"

REM HubSpot — all marketing roles
python apply-bot\runner.py --job-id 1

REM All dashboard companies (test with 5)
python apply-bot\runner.py --all-dashboard --limit-jobs 5
```

## What you do on the packet page

1. Click **Open apply page** for each role (opens in your logged-in Chrome/Edge)
2. Upload CV from the path shown on the packet page
3. Copy screening answers with the **Copy answer** buttons
4. Click **Done** when submitted

Packets save to `apply-bot/packets/job_{id}/index.html`.  
All companies: `apply-bot/packets/index.html`

## Bot automation (optional)

Only if you want Playwright to fill forms:

```cmd
python apply-bot\save_login.py --site hubspot
python apply-bot\runner.py --job-id 1 --automate --use-profile
```
