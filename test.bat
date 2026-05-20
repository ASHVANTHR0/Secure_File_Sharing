@echo off
title Running Tests
color 0A
cls

echo.
echo  ==========================================
echo    SECURE FILE SHARING SYSTEM - TESTS
echo  ==========================================
echo.

cd /d %~dp0
set PYTHONPATH=%CD%
py -m pytest database/ backend/ -v --tb=short 2>nul

if %errorlevel% neq 0 (
    echo.
    echo  Running quick API tests instead...
    echo.
    py test_api.py
)

echo.
pause
