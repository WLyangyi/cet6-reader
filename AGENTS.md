# AGENTS.md

This file provides guidance to Codex (claude.ai/code) when working with code in this repository.

## 项目概述

CET-6 Reader —— 一个本地运行的英语六级阅读与词汇学习应用。后端 FastAPI 提供文章、进度、成绩、词汇状态的 REST API；前端 Vue 3 单页应用，支持精读（逐句翻译/注解/朗读）、习题、词汇本、复习。文章内容以 JSON 文件形式存放在 `content/` 中，学习数据持久化在 SQLite。

## 常用命令

环境前提：Python 3.10+（后端）、Node.js 18+（前端）。项目已带 `.venv`。

```bash
# 一键启动（创建 venv、装依赖、构建前端、启动服务，默认 http://127.0.0.1:18766）
start.bat

# 开发模式 —— 后端（uvicorn，127.0.0.1:18766，自动打开浏览器）
.venv/Scripts/python.exe backend/run.py

# 开发模式 —— 前端（Vite dev server，127.0.0.1:5173，/api 代理到 18766）
cd frontend && npm run dev

# 前端生产构建（先 vue-tsc 类型检查，再 vite build 到 frontend/dist）
cd frontend && npm run build

# 安装后端依赖（start.bat 使用清华 PyPI 镜像）
.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
```

前端 npm 走 npmmirror 镜像（见 `frontend/.npmrc`）。项目没有测试框架，改动后通过启动服务手动验证。

## 架构

### 后端 `backend/`

- `main.py` — FastAPI 应用与全部路由。启动时初始化数据库并加载文章。`/api/articles`（列表）、`/api/articles/{id}`（含进度、成绩、词汇状态）、`/api/progress`、`/api/scores`、`/api/vocab`、`/api/review`（按未掌握优先排序的复习队列）、`/api/export` / `/api/import`（学习数据整体导出/导入）。若 `frontend/dist` 存在，则在 `/` 挂载为静态站点；否则返回占位提示。
- `content.py` — 文章内容层。启动时扫描 `content/articles/*.json`，用 Pydantic 模型（`Article` 及其嵌套结构）校验后载入内存；重复 id 或格式错误会收集到 `errors()`，通过 `/api/health` 和 `/api/articles` 暴露，不会中断启动。`aggregate_vocab()` 跨文章按 `term_key`（去空格、小写）聚合同一词条的所有出处。文章排序按文件创建时间倒序，`serial` 据此编号。`POST /api/articles/reload` 可热重载内容。
- `db.py` — SQLite 数据层（`data/cet6.db`，WAL 模式）。四张表：`article_progress`（阅读进度）、`article_scores`（最佳成绩）、`vocab_state`（词条星标/掌握状态）、`review_log`（复习记录）。写入用线程锁串行化。

新增文章的正确方式：在 `content/articles/` 放一个符合 `content.py` 中 `Article` 模型的 JSON 文件（含段落句子、注释、词汇表、阅读理解、填空练习），重启或调 reload 接口即可，无需改后端代码。

### 前端 `frontend/`

Vue 3 + TypeScript + Vite + Pinia + Vue Router（hash 路由）。页面：首页（文章列表）、精读、练习、词汇本、复习、设置。

- `src/api.ts` 中的 TS 接口与后端 `content.py` 的 Pydantic 模型一一对应——改动文章 schema 时两端必须同步更新。
- Pinia stores：`reader.ts`（当前文章与进度）、`vocab.ts`（词条状态）、`settings.ts`。
- 语音朗读用浏览器 SpeechSynthesis（`composables/useSpeech.ts`）；阅读批注用 `composables/useMarginNotes.ts`。

### 翻译知识点板块 `content/translations/`

- `backend/translation_content.py` — 独立内容层，扫描 `content/translations/*.json`（一个知识点一个文件）。`_template.json.example` 是格式模板，loader 只扫 `*.json`，不会加载它。命中 `content/cet6_highfreq.json` 时自动补中文注释、常见搭配、词频并标 `tier=highfreq`；**词表只用于打标与预填，不是卡片准入门槛**——句子里的扩展词、难词、熟词僻义、易混词都要做卡片（`tier=extended / difficult / confusable`）。
- `content/cet6_highfreq.json` — 由根目录「六级高频500词 - 副本.xlsx」转换，489 行去重成 476 条；源表 427 行后缺中文注释、搭配文本前移，已按语义归位。
- 接口：`GET /api/translations`（分类目录摘要）、`GET /api/translations/{id}`（知识点详情 + 该题词卡的 `vocabState`）；`POST /api/articles/reload` 同时重载文章与翻译内容。
- 前端：路由 `/translation`、`/translation/:id`；视图 `TranslationView.vue` / `TranslationTopicView.vue`，状态机 `stores/translation.ts`，组件 `TranslationExampleCard.vue` / `TranslationWordCard.vue`。交互复刻精读页：点题展开译文、点译文里高亮词弹卡、再点全部收起；另有「显示全部译文」开关与折叠原题图（图片放 `frontend/public/translations/`）。
- 词汇联动：`main._all_vocab()` 合并文章词汇与翻译词卡，`vocab_state` 表不变；词汇本出处新增 `origin=translation`（知识点名 + 中文原句 + 跳回例题），复习队列对未复习词用稳定散列打散，避免翻译词永远排在文章词之后。

新增翻译题的正确方式：复制 `_template.json.example` 为 `xxx.json`，填入知识点规则、`examples[].sentences[]`（单句或段落逐句）、`breakdown`、易错点和 `wordCards`，重启或调 reload 接口即可，无需改代码。

### 作文模板板块 `content/essays/`

- `backend/essay_content.py` — 独立内容层，扫描 `content/essays/*.json`（一套模板一个文件），Pydantic 模型 `Essay` 校验。数据模型：`Essay` → `sections[]`（intro/body/ending，含 `template`、`original`、`upgrades[]`、body 段另有 `options[]`）、`placeholders[]`（槽位 + 填法示例）、`vocabUpgrades[]` / `patternUpgrades[]`（升级速查表）、`sampleEssay`、`notes[]`。
- 接口：`GET /api/essays`（目录摘要）、`GET /api/essays/{id}`（模板详情）；`POST /api/articles/reload` 同时重载文章、翻译与作文内容；`/api/health` 暴露 `essays` / `essay_errors`。
- 前端：路由 `/essay`、`/essay/:id`；视图 `EssayView.vue` / `EssayDetailView.vue`；无独立 store，页面直接调 `api.listEssays` / `api.getEssay`。默认展示升级后的成句，点「显示原句对照」逐处展开 `原表达 → 升级表达 → 理由`；占位符用正则高亮，论据卡片和范文可一键复制。
- 已录入「六级作文三段式模板 · 升级版」：原意不变，只升级语言；走「稳妥盘 + 每段 1–2 个亮点词」路线（保留 susceptible / indispensable / demonstrates，换掉 omnipresent 等生僻词），结尾 not only 倒装句保留。

新增作文模板的正确方式：复制 `content/essays/essay-cet6-three-part.json` 改 id 与内容，按 `Essay` 模型填 `sections` / `placeholders` / 升级表 / 范文，重启或调 reload 接口即可，无需改代码。

### 范文库板块 `content/essay-samples/`

- `backend/essay_sample_content.py` — 独立内容层，扫描 `content/essay-samples/*.json`（一篇范文一个文件），Pydantic 模型 `EssaySample` 校验。数据模型：`EssaySample` → `paragraphs[]`（intro/body/ending）→ `sentences[]`，每句含 `en` / `zh` / `source`（模板出处）/ `note`；顶层还有 `directions` / `directionsZh` / `givenSentence` / `givenSentenceZh` / `optionsUsed` / `fullText` / `templateId`（关联套用的模板 id）。
- 接口：`GET /api/essay-samples`（目录摘要）、`GET /api/essay-samples/{id}`（范文详情）；`POST /api/articles/reload` 同时重载；`/api/health` 暴露 `essaySamples` / `essay_sample_errors`。
- 前端：路由 `/writing`、`/writing/:id`；视图 `WritingView.vue` / `WritingDetailView.vue`；无独立 store，页面直接调 `api.listEssaySamples` / `api.getEssaySample`。详情页顶部题目卡（英文 Directions + 中文、给定首句 + 中文），下面按三段分区、逐句点开看译文与模板出处，底部「复制全文」。
- 已录入「六级预测 01 · 人工智能的明智使用」：给定首句照抄，第二段五选三挑 ②③⑤，全文 198 词，10 句逐句配中文译文和模板出处。

新增范文的正确方式：复制 `content/essay-samples/essay-sample-ai-wise-use.json` 改 id 与内容，按 `EssaySample` 模型填题目、逐句译文与出处、`fullText`、`templateId`，重启或调 reload 接口即可，无需改代码。

已录入课件「必考点 01-18」：第一批 `kp01-...json` ~ `kp09-...json`，第二批 `kp10-...json` ~ `kp18-...json`，共 18 个知识点、109 道例题、569 张知识卡片实例（词卡字典 373 个词条）。原题截图共 61 张，放在 `frontend/public/translations/kpNN-MM.ext`，知识点详情页可折叠查看课件页原图，每道例题也能展开自己的题目截图。截图被裁掉或只给中文的译文由 AI 补全，`example.tags` 中标了 `译文补全`，便于人工核对。第二批新增分类：伴随与条件、态度与评价、措施与实施、作用与贡献、因果与使能、并列与递进、方式与目的、文化意象、数量与占比。

### 数据流

前端开发模式下 `/api` 由 Vite 代理到 18766 后端；生产模式后端直接托管 `frontend/dist`，同源无代理。所有学习数据（进度、成绩、词汇状态）都在本地 SQLite，可通过设置页的导出/导入接口迁移。
