@echo off
REM ============================================================
REM  Windows task runner - the same targets as the Makefile.
REM  Windows has no `make`, so this exists so the repo works from
REM  cmd.exe with nothing extra installed.
REM
REM  Usage:  run install
REM          run test
REM          run smoke
REM ============================================================
setlocal EnableDelayedExpansion
cd /d "%~dp0"

if "%~1"=="" goto :help
if /i "%~1"=="help" goto :help
if /i "%~1"=="/?" goto :help

REM ---- locate python -----------------------------------------
set "PY=python"
where python >nul 2>&1
if errorlevel 1 (
  where py >nul 2>&1
  if errorlevel 1 (
    echo [ERROR] Python was not found on PATH.
    echo         Install it from python.org, or run: choco install python
    exit /b 1
  )
  set "PY=py"
)

REM ---- locate node -------------------------------------------
where npm >nul 2>&1
if errorlevel 1 (
  echo [WARN] npm was not found on PATH. Node targets will not work.
  echo        Install Node 22 from nodejs.org, or run: choco install nodejs-lts
)

set "TARGET=%~1"

if /i "%TARGET%"=="install"        goto :install
if /i "%TARGET%"=="install-python" goto :install_python
if /i "%TARGET%"=="install-node"   goto :install_node
if /i "%TARGET%"=="test"           goto :test
if /i "%TARGET%"=="test-python"    goto :test_python
if /i "%TARGET%"=="test-node"      goto :test_node
if /i "%TARGET%"=="smoke"          goto :smoke
if /i "%TARGET%"=="api"            goto :api
if /i "%TARGET%"=="ui"             goto :ui
if /i "%TARGET%"=="perf"           goto :perf
if /i "%TARGET%"=="serve"          goto :serve
if /i "%TARGET%"=="report"         goto :report
if /i "%TARGET%"=="typecheck"      goto :typecheck
if /i "%TARGET%"=="clean"          goto :clean
if /i "%TARGET%"=="doctor"         goto :doctor
if /i "%TARGET%"=="learn"          goto :learn
if /i "%TARGET%"=="learn-lab"      goto :learn_lab
if /i "%TARGET%"=="learn-solutions" goto :learn_solutions

echo [ERROR] Unknown target: %TARGET%
echo.
goto :help

REM ------------------------------------------------------------
:install
call :install_python
if errorlevel 1 exit /b 1
call :install_node
if errorlevel 1 exit /b 1
echo.
echo [OK] Both stacks installed. Next: run test
goto :eof

:install_python
echo === Installing the Python stack ===
%PY% -m pip install --upgrade pip
%PY% -m pip install -r python\requirements.txt
if errorlevel 1 exit /b 1
REM NOTE: --with-deps is Linux-only. On Windows the browser bundle is enough.
%PY% -m playwright install chromium
if errorlevel 1 exit /b 1
echo [OK] Python stack ready.
goto :eof

:install_node
echo === Installing the Node stack ===
pushd node
call npm ci
if errorlevel 1 (
  echo [INFO] npm ci failed ^(usually a missing or stale lockfile^) - trying npm install
  call npm install
  if errorlevel 1 ( popd & exit /b 1 )
)
call npx playwright install chromium
if errorlevel 1 ( popd & exit /b 1 )
popd
echo [OK] Node stack ready.
goto :eof

REM ------------------------------------------------------------
:test
call :test_python
if errorlevel 1 exit /b 1
call :test_node
if errorlevel 1 exit /b 1
goto :eof

:test_python
echo === pytest-playwright suite ===
pushd python
%PY% -m pytest -n auto
set "RC=!ERRORLEVEL!"
popd
exit /b !RC!

:test_node
echo === Playwright Test suite ===
pushd node
call npx playwright test
set "RC=!ERRORLEVEL!"
popd
exit /b !RC!

REM ------------------------------------------------------------
REM Each target runs both stacks and reports the first non-zero exit code.
REM Written as plain blocks rather than `&`-chained one-liners because
REM %ERRORLEVEL% expands at parse time on a chained line and would always
REM read as 0 - a genuinely nasty way to make a red suite look green.
:smoke
echo === Smoke: both stacks ===
pushd python
%PY% -m pytest -m smoke
set "RC1=!ERRORLEVEL!"
popd
pushd node
call npx playwright test --grep @smoke
set "RC2=!ERRORLEVEL!"
popd
if not "!RC1!"=="0" exit /b !RC1!
exit /b !RC2!

:api
echo === API tests only ^(no browser^) ===
pushd python
%PY% -m pytest -m api
set "RC1=!ERRORLEVEL!"
popd
pushd node
call npx playwright test --project=api
set "RC2=!ERRORLEVEL!"
popd
if not "!RC1!"=="0" exit /b !RC1!
exit /b !RC2!

:ui
echo === Browser tests only ===
pushd python
%PY% -m pytest -m ui
set "RC1=!ERRORLEVEL!"
popd
pushd node
call npx playwright test --project=chromium
set "RC2=!ERRORLEVEL!"
popd
if not "!RC1!"=="0" exit /b !RC1!
exit /b !RC2!

REM ------------------------------------------------------------
:perf
where k6 >nul 2>&1
if errorlevel 1 (
  echo [ERROR] k6 is not installed. Run: choco install k6
  exit /b 1
)
echo === Starting the app for the load run ===
start "taskboard-perf" /min %PY% app\server.py --port 8000 --db db\perf.db --reset
timeout /t 3 /nobreak >nul
k6 run perf\todos-load.js
set "RC=!ERRORLEVEL!"
taskkill /fi "WINDOWTITLE eq taskboard-perf" /f >nul 2>&1
exit /b !RC!

:serve
echo Serving on http://127.0.0.1:8000  ^(Ctrl+C to stop^)
%PY% app\server.py --port 8000 --db db\dev.db --reset
goto :eof

:report
pushd node
call npx playwright show-report
popd
goto :eof

:typecheck
pushd node
call npx tsc --noEmit
set "RC=!ERRORLEVEL!"
popd
if "!RC!"=="0" echo [OK] Typecheck clean.
exit /b !RC!

REM ------------------------------------------------------------
:clean
echo === Removing generated output ===
for %%D in (
  "python\artifacts" "python\results" "python\.pytest_cache"
  "node\playwright-report" "node\test-results" "node\results"
) do if exist %%D rmdir /s /q %%D
if exist perf\summary.json del /q perf\summary.json
if exist db\*.db del /q db\*.db
for /d /r %%D in (__pycache__) do if exist "%%D" rmdir /s /q "%%D"
echo [OK] Clean.
goto :eof

REM ------------------------------------------------------------
REM  Labs. These FAIL until you write them - that is the point.
:learn
echo === Lab progress ===
echo.
pushd python
%PY% -m pytest learn --ignore=learn/solutions -q --no-header -rN
popd
echo.
echo Failures above are your worklist.
echo Start with docs\labs\01-api.md, then python\learn\test_lab01_api.py
goto :eof

:learn_lab
if "%~2"=="" (
  echo Usage: run learn-lab 01          [extra pytest args]
  echo        run learn-lab 01 -k login
  echo        run learn-lab 04 --headed --slowmo 500
  exit /b 1
)
REM Shift past "learn-lab" and the lab number, pass the rest through to pytest.
set "LAB=%~2"
set "EXTRA="
shift
shift
:learn_lab_args
if "%~1"=="" goto :learn_lab_run
set "EXTRA=!EXTRA! %~1"
shift
goto :learn_lab_args
:learn_lab_run
pushd python
%PY% -m pytest learn\test_lab!LAB!*.py !EXTRA!
set "RC=!ERRORLEVEL!"
popd
exit /b !RC!

:learn_solutions
if not exist "python\learn\solutions" (
  echo python\learn\solutions\ is not here - it is kept out of the repo on purpose.
  echo.
  echo Copy it in from:  D:\Growth_road_map\lab-solutions
  echo             to:  python\learn\solutions
  echo.
  echo It is gitignored, so it can never be pushed by accident.
  exit /b 1
)
echo === Worked solutions ===
pushd python
%PY% -m pytest learn\solutions -q
set "RC=!ERRORLEVEL!"
popd
exit /b !RC!

REM ------------------------------------------------------------
:doctor
echo === Environment check ===
echo.
echo Python:
%PY% --version 2>&1
echo.
echo Node:
node --version 2>&1
echo npm:
call npm --version 2>&1
echo.
echo Git:
git --version 2>&1
echo.
echo Installed test packages:
%PY% -m pip show playwright pytest-playwright 2>&1 | findstr /i "Name Version"
echo.
echo If Python is 3.14, make sure playwright is 1.62.0 or newer.
goto :eof

REM ------------------------------------------------------------
:help
echo.
echo   TaskBoard test suite - Windows runner
echo.
echo   run doctor          Check your environment first
echo   run install         Install both stacks + chromium
echo.
echo   LABS - the practice track ^(these fail until you write them^)
echo   run learn           Show your lab progress
echo   run learn-lab 01    Work one lab  ^(01 api, 02 sql, 04 playwright^)
echo   run learn-solutions Worked answers
echo.
echo   run test            Run everything
echo   run smoke           30-second confidence check
echo   run api             API tests only, no browser
echo   run ui              Browser tests only
echo   run serve           Run the app at http://127.0.0.1:8000
echo   run report          Open the last Playwright HTML report
echo   run typecheck       tsc --noEmit
echo   run perf            k6 load profile ^(needs k6^)
echo   run clean           Remove generated output
echo.
REM Delayed expansion is on, so a literal "!" must be escaped as "^!".
echo   Sign in with:  terry / Passw0rd^!
echo.
goto :eof
