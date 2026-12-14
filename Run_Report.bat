@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title Trace_Report - Siavash Darian
set "PYTHONUTF8=1"
set "PY=py -3"
where py >nul 2>&1 || set "PY=python"
if exist "%~dp0.venv\Scripts\python.exe" set PY="%~dp0.venv\Scripts\python.exe"
%PY% -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
if errorlevel 1 goto missing
%PY% -c "import openpyxl" >nul 2>&1
if errorlevel 1 goto deps
%PY% "%~dp0trace_report.py" %*
set "rc=%errorlevel%"
goto done
:missing
echo Install Python 3.11 or newer and add it to PATH.
set "rc=1"
goto done
:deps
echo Missing openpyxl. Run this command once:
echo %PY% -m pip install -r "%~dp0requirements.txt"
set "rc=1"
:done
pause
exit /b %rc%
