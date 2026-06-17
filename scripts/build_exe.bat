@echo off
chcp 65001 >nul
setlocal

cd /d "%~dp0.."
set "ROOT=%CD%"

echo ============================================================
echo  PyInstaller exe 빌드
echo ============================================================
echo.
echo [1] 가상환경 생성 및 의존성 설치
echo [2] PyInstaller로 exe 빌드
echo [3] config.yaml을 dist 폴더에 복사
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo Python이 필요합니다.
    exit /b 1
)

if not exist "%ROOT%\.venv" (
    python -m venv "%ROOT%\.venv"
)

call "%ROOT%\.venv\Scripts\activate.bat"
pip install -r "%ROOT%\requirements.txt"
pip install pyinstaller

echo.
echo [build] PyInstaller 실행 중...

pyinstaller ^
  --name nasdaq-tick-collector ^
  --onedir ^
  --console ^
  --clean ^
  --add-data "config.yaml;." ^
  --hidden-import yaml ^
  --paths "%ROOT%" ^
  "%ROOT%\run.py"

if errorlevel 1 (
    echo [build] 빌드 실패
    exit /b 1
)

copy /Y "%ROOT%\config.yaml" "%ROOT%\dist\nasdaq-tick-collector\config.yaml" >nul
if not exist "%ROOT%\dist\nasdaq-tick-collector\data" mkdir "%ROOT%\dist\nasdaq-tick-collector\data"
if not exist "%ROOT%\dist\nasdaq-tick-collector\logs" mkdir "%ROOT%\dist\nasdaq-tick-collector\logs"

echo.
echo [build] 완료: dist\nasdaq-tick-collector\
echo.
echo 배포 방법:
echo   1. dist\nasdaq-tick-collector\ 폴더 전체를 대상 PC로 복사
echo   2. config.yaml에서 symbols, repo_url 등 수정
echo   3. nasdaq-tick-collector.exe 실행 (Python 불필요)
echo.
echo onefile 단일 exe가 필요하면:
echo   pyinstaller --onefile --add-data "config.yaml;." run.py
echo   (onefile은 config.yaml을 exe와 같은 폴더에 두어야 함)
echo.
exit /b 0
