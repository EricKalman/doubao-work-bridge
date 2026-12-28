@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
  python build.py %*
) else (
  py -3 build.py %*
)
pause
endlocal
