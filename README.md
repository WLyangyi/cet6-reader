# CET-6 Reader

一个本地运行的英语六级阅读与词汇学习应用。后端用 FastAPI 提供文章、学习进度、成绩和词汇状态的 REST API；前端是 Vue 3 单页应用，支持精读、习题、词汇本、复习、翻译知识点练习和作文模板学习。所有学习数据保存在本地 SQLite，内容以 JSON 文件存放，方便自行扩充。

## 功能

- **精读**：逐句翻译与注解、词卡弹窗、句子朗读、阅读批注
- **习题**：阅读理解判断题与填空练习，记录最佳成绩
- **词汇本**：跨文章聚合词条，星标 / 掌握状态管理
- **复习**：按未掌握优先排序的复习队列，记录复习结果
- **翻译知识点**：18 个必考点、109 道例题、569 张知识卡片，课件原图可折叠查看
- **作文模板**：六级三段式模板升级版，逐句对照原句与升级句，五选三论据、占位符填法示例、词汇句式升级速查表
- **范文库**：用模板写成的真题范文，逐句点开看中文译文与模板出处，可一键复制全文
- **数据迁移**：设置页支持学习数据整体导出 / 导入

## 技术栈

| 层 | 技术 |
| --- | --- |
| 后端 | Python 3.10+、FastAPI、Uvicorn、Pydantic 2、SQLite |
| 前端 | Vue 3、TypeScript、Vite 8、Pinia、Vue Router |
| 内容 | JSON 文件（`content/articles/`、`content/translations/`、`content/essays/`、`content/essay-samples/`） |

## 快速开始

### 一键启动（推荐）

双击项目根目录下的 `start.bat`。脚本会自动完成：创建虚拟环境 → 安装后端依赖 → 构建前端 → 启动服务并打开浏览器。

启动后访问 <http://127.0.0.1:18766>。

### 开发模式

需要两个终端：

```bash
# 终端 1：后端
.venv/Scripts/python.exe backend/run.py

# 终端 2：前端
cd frontend
npm run dev
```

前端开发服务器在 <http://127.0.0.1:5173>，`/api` 请求自动代理到后端 18766 端口。

## 环境要求

- Python 3.10+（已在 3.13.5 验证）
- Node.js 20.19+ 或 22.12+（Vite 8 的最低要求，已在 22.22.2 验证）
- npm（随 Node.js 安装）

在另一台电脑上从零配置，见 [STARTUP.md](STARTUP.md)。

## 目录结构

```text
.
├── backend/                 FastAPI 应用与数据层
│   ├── main.py              REST API 路由与静态站点托管
│   ├── content.py           文章内容加载与词汇聚合
│   ├── translation_content.py  翻译知识点内容加载
│   ├── essay_content.py     作文模板内容加载
│   ├── essay_sample_content.py 范文内容加载
│   ├── db.py                SQLite 数据层
│   └── run.py               开发服务器启动脚本
├── content/
│   ├── articles/            文章 JSON（每篇一个文件）
│   ├── translations/        翻译知识点 JSON（每个知识点一个文件）
│   ├── essays/              作文模板 JSON（每套模板一个文件）
│   ├── essay-samples/       范文 JSON（每篇范文一个文件）
│   └── cet6_highfreq.json   六级高频词表（用于词卡打标）
├── data/
│   └── cet6.db              学习数据库，首次启动自动创建
├── frontend/
│   ├── src/                 Vue 3 源码
│   ├── public/translations/ 课件原题截图
│   └── dist/                前端构建产物
├── AGENTS.md                项目架构说明
├── start.bat                一键启动脚本
└── STARTUP.md               跨电脑启动与配置指南
```

## API 概览

| 接口 | 用途 |
| --- | --- |
| `GET /api/health` | 健康检查与内容加载错误 |
| `GET /api/articles` | 文章列表 |
| `GET /api/articles/{id}` | 文章详情（含进度、成绩、词汇状态） |
| `GET /api/translations` | 翻译知识点目录 |
| `GET /api/translations/{id}` | 知识点详情 |
| `GET /api/essays` | 作文模板目录 |
| `GET /api/essays/{id}` | 作文模板详情 |
| `GET /api/essay-samples` | 范文目录 |
| `GET /api/essay-samples/{id}` | 范文详情（逐句译文与出处） |
| `GET /api/progress` / `/api/scores` / `/api/vocab` | 学习数据 |
| `GET /api/review` | 复习队列 |
| `GET /api/export` / `POST /api/import` | 学习数据导出 / 导入 |
| `POST /api/articles/reload` | 热重载文章、翻译、作文模板与范文内容 |

完整接口定义见 `backend/main.py`。

## 扩充内容

新增文章：在 `content/articles/` 放一个符合 `backend/content.py` 中 `Article` 模型的 JSON 文件，重启或调 reload 接口即可。

新增翻译知识点：复制 `content/translations/_template.json.example` 为 `xxx.json`，填入规则与例题后重启或调 reload 接口。

新增作文模板：在 `content/essays/` 放一个符合 `backend/essay_content.py` 中 `Essay` 模型的 JSON 文件（参考现有 `essay-cet6-three-part.json`），重启或调 reload 接口即可。模板可包含多个段落、每段多条备选论据、占位符填法示例、词汇 / 句式升级表和范文。

新增范文：在 `content/essay-samples/` 放一个符合 `backend/essay_sample_content.py` 中 `EssaySample` 模型的 JSON 文件（参考现有 `essay-sample-ai-wise-use.json`），填入题目 Directions、给定首句、逐句英文 + 中文译文 + 模板出处、`fullText` 和 `templateId`，重启或调 reload 接口即可。

前端 `frontend/src/api.ts` 的 TS 接口与后端 Pydantic 模型一一对应，改动文章 schema 时两端需同步更新。
