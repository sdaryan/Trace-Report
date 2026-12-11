@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title Trace_Report - Siavash Darian
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
if exist ".venv\Scripts\python.exe" goto deps
echo Preparing the project environment...
where py >nul 2>&1
if errorlevel 1 goto fallback
py -3 -m venv .venv
if not errorlevel 1 goto deps
:fallback
python -m venv .venv
if errorlevel 1 goto fail
:deps
".venv\Scripts\python.exe" -c "import openpyxl, pyfiglet, colorama" >nul 2>&1
if not errorlevel 1 goto run
echo Installing project dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
:run
".venv\Scripts\python.exe" trace_report.py %1
set "rc=%errorlevel%"
goto done
:fail
echo Setup failed. Install Python 3.10 or newer and check your internet connection.
set "rc=1"
:done
popd
pause
exit /b %rc%
