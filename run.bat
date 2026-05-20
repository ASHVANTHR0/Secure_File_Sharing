@echo off
title Secure File Sharing System
color 0A
cls

echo.
echo  =============================================
echo        SECURE FILE SHARING SYSTEM
echo  =============================================
echo.

REM ── Check Python ──────────────────────────────
py --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo  [FAIL] Python not found. Please install Python.
    pause & exit /b 1
)
echo  [OK] Python found

REM ── Check Node / npm ──────────────────────────
npm --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo  [FAIL] npm not found. Please install Node.js.
    pause & exit /b 1
)
echo  [OK] Node.js found

REM ── Check .env ────────────────────────────────
if not exist ".env" (
    color 0C
    echo  [FAIL] .env file missing from project root.
    pause & exit /b 1
)
echo  [OK] .env found

echo.
echo  ---------------------------------------------
echo   Setting up...
echo  ---------------------------------------------
echo.

REM ── Backend dependencies ──────────────────────
echo  [1/4] Installing Python dependencies...
py -m pip install -q -r backend\requirements.txt
if %errorlevel% neq 0 (
    echo  [FAIL] Could not install backend dependencies.
    pause & exit /b 1
)
echo  [OK] Backend dependencies ready

REM ── Init DB ───────────────────────────────────
echo  [2/4] Initialising database...
if not exist "uploads" mkdir uploads
set PYTHONPATH=%CD%
py -m backend.init_db >nul 2>&1
if %errorlevel% neq 0 (
    echo  [FAIL] Database init failed. Check PostgreSQL is running and .env is correct.
    pause & exit /b 1
)
echo  [OK] Database ready

REM ── Frontend dependencies ─────────────────────
echo  [3/4] Checking frontend dependencies...
if not exist "frontend\node_modules" (
    echo       Installing npm packages...
    cd frontend & call npm install --silent & cd ..
)
echo  [OK] Frontend dependencies ready

REM ── Launch servers ────────────────────────────
echo  [4/4] Launching servers...
echo.

set ROOT=%CD%
set BACKEND_PORT=8000
set FRONTEND_PORT=3000

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_servers.ps1" -Root "%ROOT%" -BackendPort %BACKEND_PORT% -FrontendPort %FRONTEND_PORT%
