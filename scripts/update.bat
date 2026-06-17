@echo off
chcp 65001 >nul
setlocal

cd /d "%~dp0.."
set "ROOT=%CD%"

echo [update] GitHub 자동 업데이트 확인...

where git >nul 2>&1
if errorlevel 1 (
    echo [update] Git이 설치되어 있지 않습니다. 업데이트를 건너뜁니다.
    exit /b 0
)

if not exist "%ROOT%\.git" (
    echo [update] .git 폴더가 없습니다. clone 후 사용하세요:
    echo   git clone YOUR_REPO_URL "%ROOT%"
    exit /b 0
)

git -C "%ROOT%" fetch --quiet 2>nul
if errorlevel 1 (
    echo [update] git fetch 실패
    exit /b 0
)

for /f "delims=" %%L in ('git -C "%ROOT%" rev-parse HEAD 2^>nul') do set "LOCAL=%%L"
for /f "delims=" %%L in ('git -C "%ROOT%" rev-parse @{u} 2^>nul') do set "REMOTE=%%L"

if "%LOCAL%"=="%REMOTE%" (
    echo [update] 이미 최신 버전입니다.
    exit /b 0
)

echo [update] 새 커밋 발견. git pull 실행...
git -C "%ROOT%" pull --ff-only
if errorlevel 1 (
    echo [update] pull 실패. 로컬 변경 충돌 여부를 확인하세요.
    exit /b 1
)

echo [update] 업데이트 완료.
exit /b 0
