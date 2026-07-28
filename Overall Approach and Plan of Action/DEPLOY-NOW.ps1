# Deploy Get Hired Command Center to Vercel
# Right-click -> Run with PowerShell, OR paste into PowerShell

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path "package.json")) {
  Write-Host "ERROR: Run this from the Overall Approach and Plan of Action folder." -ForegroundColor Red
  exit 1
}

Write-Host "`n[1/3] Building..." -ForegroundColor Cyan
npm run build

Write-Host "`n[2/3] Vercel pull + build package..." -ForegroundColor Cyan
npx vercel pull --yes --environment=production
npx vercel build --prod --yes

Write-Host "`n[3/3] Deploying production..." -ForegroundColor Cyan
npx vercel deploy --prebuilt --prod --yes

Write-Host "`nDone. Open the Production URL shown above." -ForegroundColor Green
