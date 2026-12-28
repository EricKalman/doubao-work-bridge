@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0DoubaoWorkBridge.exe" (
  echo [ERROR] DoubaoWorkBridge.exe not found. Extract the whole ZIP first.
  pause
  exit /b 1
)
"%~dp0DoubaoWorkBridge.exe" --deploy --clean
echo.
echo Clean reinstall mode: resets config and login state (old files backed up, never deleted).
echo History DB and downloaded deliverables are KEPT.
echo Scan QR code once after restarting WorkBuddy.
timeout /t 6 >nul
endlocal
