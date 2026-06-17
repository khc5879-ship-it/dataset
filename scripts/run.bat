@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

REM ============================================================
REM  나스닥 틱 수집기 실행 (Windows)
REM  1) GitHub 자동 업데이트
REM  2) Python 가상환경 또는 exe 실행
REM ============================================================

cd /d "%~dp0.."
set "ROOT=%CD%"

echo [run] 작업 디렉터리: %ROOT%

REM --- 1. 자동 업데이트 ---
if exist "%ROOT%\scripts\update.bat" (
    call "%ROOT%\scripts\update.bat"
)

REM --- 2. 실행 ---
if exist "%ROOT%\dist\nasdaq-tick-collector\nasdaq-tick-collector.exe" (
    echo [run] PyInstaller 빌드 exe 실행
    "%ROOT%\dist\nasdaq-tick-collector\nasdaq-tick-collector.exe" %*
    exit /b !ERRORLEVEL!
)

if exist "%ROOT%\dist\nasdaq-tick-collector.exe" (
    echo [run] PyInstaller onefile exe 실행
    "%ROOT%\dist\nasdaq-tick-collector.exe" %*
    exit /b !ERRORLEVEL!
)

if exist "%ROOT%\.venv\Scripts\python.exe" (
    echo [run] 가상환경 Python 실행
    "%ROOT%\.venv\Scripts\python.exe" "%ROOT%\run.py" %*
    exit /b !ERRORLEVEL!
)

where python >nul 2>&1
if !ERRORLEVEL! equ 0 (
    echo [run] 시스템 Python 실행
    python "%ROOT%\run.py" %*
    exit /b !ERRORLEVEL!
)

echo [run] Python을 찾을 수 없습니다. .venv 생성 또는 exe 빌드를 실행하세요.
exit /b 1
