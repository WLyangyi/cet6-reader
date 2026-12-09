# CET-6 Reader 跨电脑启动指南

本文面向在新电脑上从零运行本项目。按步骤操作即可，全过程不需要改动代码。

---

## 一、环境准备

### 1. 需要安装的软件

| 软件 | 版本要求 | 说明 |
| --- | --- | --- |
| Python | 3.10+，推荐 3.11 / 3.12 / 3.13 | 已在 3.13.5 验证 |
| Node.js | 20.19+ 或 22.12+ | Vite 8 的最低要求；已在 22.22.2 验证 |
| npm | 随 Node.js 一起安装 | 无需单独安装 |
| Git | 任意较新版本 | 仅用于拉取代码，也可手动下载压缩包 |

> 注意：项目早期说明写的是 Node.js 18+，但实际使用的 Vite 8 要求 Node 20.19+ 或 22.12+，装 18 会在构建前端时报错。

### 2. 安装与验证

**Python**：到 [python.org](https://www.python.org/downloads/) 下载安装，安装时勾选 **Add Python to PATH**。

```powershell
python --version
```

**Node.js**：到 [nodejs.org](https://nodejs.org/) 下载 LTS 版本（22.x 即可），默认安装会带上 npm。

```powershell
node --version
npm --version
```

如果提示"不是内部或外部命令"，说明环境变量 PATH 没配好，重新运行安装包并选择修复，或手动把安装目录加入 PATH。

---

## 二、获取项目代码

```powershell
git clone https://github.com/WLyangyi/cet6-reader.git
cd cet6-reader
```

如果网络访问 GitHub 失败，可以配置代理后重试，或让本机已有代理软件处于开启状态：

```powershell
git config --global http.proxy http://127.0.0.1:端口
git config --global https.proxy http://127.0.0.1:端口
```

> 仓库里包含了 `.venv`、`node_modules`、`dist` 和 `data/cet6.db`。这些目录是上一台电脑的产物，**建议按下文说明重建**，不要直接依赖它们。

---

## 三、后端配置（Python）

### 1. 删除旧虚拟环境并重建

仓库中附带的 `.venv` 是从旧电脑复制过来的，里面的路径和 Python 版本与本机很可能不一致。请先删除，再重建：

```powershell
# PowerShell / CMD
rmdir /s /q .venv
python -m venv .venv
```

Python 3.13 用户注意：`venv` 默认不会自带 pip，如果下一步提示缺少 pip，先执行：

```powershell
.venv\Scripts\python.exe -m ensurepip --upgrade
```

### 2. 安装依赖

依赖固定在 `backend/requirements.txt`（fastapi 0.159.1、uvicorn 0.54.0、pydantic 2.14.1），使用清华镜像安装：

```powershell
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r backend\requirements.txt
```

验证安装成功：

```powershell
.venv\Scripts\python.exe -c "import fastapi, uvicorn, pydantic; print('backend ok')"
```

输出 `backend ok` 即可。

---

## 四、前端配置（Node.js）

### 1. 删除旧依赖目录

`node_modules` 里含有平台相关的二进制文件，跨电脑后可能不可用。删除后重装：

```powershell
# PowerShell / CMD
cd frontend
rmdir /s /q node_modules
```

### 2. 安装依赖

`frontend/.npmrc` 已经配置好 npmmirror 镜像，直接安装即可：

```powershell
npm install
```

依赖版本锁定在 `package-lock.json`，不需要手动指定。

### 3. 构建前端

```powershell
npm run build
```

该命令先执行 `vue-tsc --noEmit` 类型检查，再输出到 `frontend/dist/`。看到 `built in ...` 即成功。

回到项目根目录：

```powershell
cd ..
```

---

## 五、启动应用

### 方式 A：一键启动（推荐）

在项目根目录双击 `start.bat`，或命令行执行：

```powershell
start.bat
```

脚本会自动完成：检查服务状态 → 检查端口 → 创建虚拟环境（如缺失）→ 安装依赖（如缺失）→ 构建前端（如 `dist` 缺失）→ 启动服务并打开浏览器。

访问：<http://127.0.0.1:18766>

> 因为上一步已经构建好了 `dist`，脚本会跳过构建，启动更快。

### 方式 B：开发模式（改代码时用）

需要两个终端，都在项目根目录运行：

**终端 1 —— 后端：**

```powershell
.venv\Scripts\python.exe backend\run.py
```

服务地址 <http://127.0.0.1:18766>，会自动打开浏览器。

**终端 2 —— 前端：**

```powershell
cd frontend
npm run dev
```

访问 <http://127.0.0.1:5173>。前端开发服务器的 `/api` 请求会自动代理到后端 18766 端口。

> 开发模式下请访问 5173 端口，不要直接访问 18766，否则看到的是上一次构建的前端页面。

---

## 六、数据说明

### 1. 学习数据库

数据库在 `data/cet6.db`，首次启动时自动建表，不需要手动初始化。里面保存阅读进度、最佳成绩、词条星标 / 掌握状态和复习记录。

仓库里附带了原电脑的 `cet6.db`。按你的需求处理：

- **想保留原电脑的学习记录**：什么都不做，直接用。
- **想在新电脑从头开始**：把 `data/cet6.db` 改名或删除，启动时会自动创建一个空库。

也可用设置页的导出 / 导入功能，在两个环境之间迁移学习数据。

### 2. 内容文件

- 文章：`content/articles/*.json`
- 翻译知识点：`content/translations/*.json`（`_template.json.example` 是模板，不会被加载）
- 作文模板：`content/essays/*.json`（每套模板一个文件，参考 `essay-cet6-three-part.json`）
- 范文：`content/essay-samples/*.json`（每篇范文一个文件，参考 `essay-sample-ai-wise-use.json`）
- 高频词表：`content/cet6_highfreq.json`

新增或修改内容后，重启服务，或调用热重载接口：

```powershell
curl -X POST http://127.0.0.1:18766/api/articles/reload
```

加载是否有错误，可查看 <http://127.0.0.1:18766/api/health>，其中 `essay_errors` 对应作文模板、`essay_sample_errors` 对应范文。

### 3. 课件截图

原题截图在 `frontend/public/translations/`，共 61 张。它们会随前端构建一起复制到 `dist/translations/`。

---

## 七、常见问题

**端口 18766 被占用**

`start.bat` 会提示。找出占用进程并结束：

```powershell
netstat -ano | findstr :18766
taskkill /PID <进程号> /F
```

或改 `backend/run.py` 里的 `PORT`，同时改 `frontend/vite.config.ts` 中代理的 `/api` 目标端口。

**前端页面空白或 API 报 404**

- 开发模式请访问 `http://127.0.0.1:5173`，不是 18766。
- 一键启动模式请访问 `http://127.0.0.1:18766`。
- 如果改过前端代码但没重新构建，在 `frontend/` 下重新执行 `npm run build`。

**`npm run build` 报 Node 版本错误**

说明 Node 版本低于 20.19。升级到 Node.js 22.x 后重装依赖：

```powershell
cd frontend
rmdir /s /q node_modules
npm install
npm run build
```

**pip 安装依赖很慢或超时**

确认使用了清华镜像（见第三节命令）。也可以加超时参数：`--default-timeout=60`。

**Python 装了但 `python` 命令找不到**

安装时勾选了 Add Python to PATH 吗？没有的话重新运行安装包选择 Modify / Repair，勾选后重启终端。

**项目放在中文路径下会有问题吗**

当前项目就在 `D:\英语` 下正常运行。如果遇到编码相关报错，可先把项目移到纯英文路径（如 `D:\cet6-reader`）再试。

---

## 八、日常命令速查

```powershell
# 一键启动
start.bat

# 后端开发服务器
.venv\Scripts\python.exe backend\run.py

# 前端开发服务器（另一个终端）
cd frontend && npm run dev

# 重新构建前端
cd frontend && npm run build

# 同步最新代码
git pull

# 内容更新后热重载
curl -X POST http://127.0.0.1:18766/api/articles/reload
```

更多架构细节见 [README.md](README.md) 和 `AGENTS.md`。
