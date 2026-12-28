@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0DoubaoWorkBridge.exe" (
  echo [ERROR] DoubaoWorkBridge.exe not found. Extract the whole ZIP first.
  pause
  exit /b 1
)
"%~dp0DoubaoWorkBridge.exe" --deploy
echo.
echo Upgrade mode: keeps config, login, history and downloads.
echo Fully quit and restart WorkBuddy once it says Deploy Success.
timeout /t 5 >nul
endlocal
