@echo off
setlocal
cd /d "%~dp0"

set "HEALTH_CODE="
for /f "usebackq delims=" %%c in (`curl -s -o NUL -w "%%{http_code}" --max-time 5 http://127.0.0.1:18766/api/health 2^>nul`) do set "HEALTH_CODE=%%c"
if "%HEALTH_CODE%"=="200" (
  echo CET-6 Reader is already running at http://127.0.0.1:18766
  start "" "http://127.0.0.1:18766"
  exit /b 0
)

netstat -ano | findstr "LISTENING" | findstr ":18766" >nul
if not errorlevel 1 (
  echo [ERROR] Port 18766 is occupied by another program, not CET-6 Reader.
  echo         Close that program, or change the port in backend\run.py, then try again.
  pause
  exit /b 1
)

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python not found. Please install Python 3.10+ and add it to PATH.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating Python virtual environment...
  python -m venv .venv
)

echo [2/3] Checking backend dependencies...
".venv\Scripts\python.exe" -c "import fastapi, uvicorn, pydantic" >nul 2>nul
if errorlevel 1 (
  echo Installing backend dependencies...
  ".venv\Scripts\python.exe" -m pip install -q --default-timeout=60 -i https://pypi.tuna.tsinghua.edu.cn/simple -r backend\requirements.txt
)

if not exist "frontend\dist\index.html" (
  where npm >nul 2>nul
  if errorlevel 1 (
    echo [ERROR] Node.js/npm not found. Please install Node.js 18+ and add it to PATH.
    pause
    exit /b 1
  )
  echo [3/3] Building frontend...
  pushd frontend
  if not exist "node_modules" call npm install
  call npm run build
  popd
)

echo Starting CET-6 Reader...
".venv\Scripts\python.exe" backend\run.py
pause
