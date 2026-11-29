# 项目长期记忆

## 版本库

- GitHub 仓库：`https://github.com/WLyangyi/cet6-reader`（公开，主分支 `main`）
- 仓库级提交身份：`WLyangyi` / `168429253+WLyangyi@users.noreply.github.com`
- 推送注意：本机环境变量里的代理 `http://127.0.0.1:57665` 对 git HTTPS 隧道返回 502，直接 push 会失败。需绕过代理：
  `env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY git -C "D:/英语" push origin main`
- 仓库附带 `.venv`、`node_modules`、`dist`、`data/cet6.db`（用户选择全部提交）。

## 环境与文档

- 实测环境：Python 3.13.5、Node 22.22.2、npm 10.9.7。
- Vite 8.3.5 要求 Node `^20.19.0 || >=22.12.0`（AGENTS.md 中写的 18+ 偏低，已在新文档中更正）。
- 根目录 `README.md`：项目概览、功能、快速开始、API 概览。
- 根目录 `STARTUP.md`：跨电脑启动指南（环境配置、依赖安装、两种启动模式、数据迁移、常见问题）。
