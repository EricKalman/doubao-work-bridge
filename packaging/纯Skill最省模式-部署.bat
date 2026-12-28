@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0DoubaoWorkBridge.exe" (
  echo [ERROR] DoubaoWorkBridge.exe not found. Extract the whole ZIP first.
  pause
  exit /b 1
)
"%~dp0DoubaoWorkBridge.exe" --deploy --skill-only
echo.
echo Pure Skill mode deploy: zero resident MCP tool definitions in context.
echo Fully quit and restart WorkBuddy once.
timeout /t 5 >nul
endlocal
