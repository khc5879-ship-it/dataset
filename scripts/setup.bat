@echo off
chcp 65001 >nul
REM 개발 환경 초기 설정 (Windows)
cd /d "%~dp0.."

python -m venv .venv
call .venv\Scripts\activate.bat
pip install -r requirements.txt

echo.
echo 설정 완료. 실행: scripts\run.bat
pause
