@echo off
REM Double-click this file or run from CMD. Uses the folder where this script lives.
cd /d "%~dp0"
if not exist package.json (
  echo ERROR: package.json not found. This script must live in the dashboard folder.
  pause
  exit /b 1
)

echo.
echo [1/4] Building dashboard + workspace copy + cold-email app...
call npm run build
if errorlevel 1 (
  echo BUILD FAILED.
  pause
  exit /b 1
)

echo.
echo [2/4] Linking Vercel project settings...
call npx vercel pull --yes --environment=production
if errorlevel 1 (
  echo vercel pull failed. Run: npx vercel login
  pause
  exit /b 1
)

echo.
echo [3/4] Packaging for Vercel (vercel build)...
call npx vercel build --prod --yes
if errorlevel 1 (
  echo vercel build failed. Trying direct deploy with .vercelignore...
  goto DIRECT
)

echo.
echo [4/4] Deploying production...
call npx vercel deploy --prebuilt --prod --yes
goto DONE

:DIRECT
echo.
echo [4/4] Direct deploy (smaller upload, excludes node_modules)...
call npx vercel --prod --yes
if errorlevel 1 (
  echo DEPLOY FAILED. If you see api-upload-free, wait 24h and run this script again.
  pause
  exit /b 1
)

:DONE
echo.
echo Done. Copy the Production URL from above.
pause
