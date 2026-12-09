@echo off
setlocal
cd /d "%~dp0"

echo ============================================================
echo   六级精读 - 手机访问模式
echo   让手机和电脑连到同一个 WiFi，然后用手机浏览器访问
echo   下方显示的『手机访问』地址。
echo ============================================================
echo.

set "HEALTH_CODE="
for /f "usebackq delims=" %%c in (`curl -s -o NUL -w "%%{http_code}" --max-time 5 http://127.0.0.1:18766/api/health 2^>nul`) do set "HEALTH_CODE=%%c"
if "%HEALTH_CODE%"=="200" (
  echo [提示] 服务已在运行，但它只监听本机，手机连不上。
  echo        请先关闭当前服务（在运行它的黑色窗口按 Ctrl+C），再重新运行本脚本。
  echo.
  pause
  exit /b 0
)

netstat -ano | findstr "LISTENING" | findstr ":18766" >nul
if not errorlevel 1 (
  echo [ERROR] 端口 18766 被占用，但不是本应用。
  echo         请关闭占用该端口的程序，或修改 backend\run.py 里的 PORT 后重试。
  pause
  exit /b 1
)

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] 未找到 Python。请安装 Python 3.10+ 并加入 PATH。
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] 创建 Python 虚拟环境...
  python -m venv .venv
)

".venv\Scripts\python.exe" -c "import fastapi, uvicorn, pydantic" >nul 2>nul
if errorlevel 1 (
  echo [2/3] 安装后端依赖...
  ".venv\Scripts\python.exe" -m pip install -q --default-timeout=60 -i https://pypi.tuna.tsinghua.edu.cn/simple -r backend\requirements.txt
)

if not exist "frontend\dist\index.html" (
  where npm >nul 2>nul
  if errorlevel 1 (
    echo [ERROR] 未找到 Node.js/npm。请安装 Node.js 18+ 并加入 PATH。
    pause
    exit /b 1
  )
  echo [3/3] 构建前端...
  pushd frontend
  if not exist "node_modules" call npm install
  call npm run build
  popd
)

echo.
echo 启动服务中...
set "CET6_HOST=0.0.0.0"
".venv\Scripts\python.exe" backend\run.py
pause
