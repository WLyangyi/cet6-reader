# 项目长期记忆

## 版本库

- GitHub 仓库：`https://github.com/WLyangyi/cet6-reader`（公开，主分支 `main`）
- 仓库级提交身份：`WLyangyi` / `168429253+WLyangyi@users.noreply.github.com`
- 推送注意：本机代理端口会变（曾为 57665，2026-12-08 为 49711）。直连 GitHub 会被重置，必须用环境变量里的代理端口且**强制 HTTP/1.1**，否则报 `Error in the HTTP2 framing layer`：
  `git -C "D:/英语" -c http.version=HTTP/1.1 -c http.proxy=http://127.0.0.1:49711 -c https.proxy=http://127.0.0.1:49711 push origin main`
  （端口从 `env | grep -i proxy` 里的 `http_proxy` 读取；push 前可用 `curl -x http://127.0.0.1:端口 https://github.com` 验证代理是否通。）
- 仓库附带 `.venv`、`node_modules`、`dist`、`data/cet6.db`（用户选择全部提交）。

## 作文模板 / 范文写作准则（2026-12-08 用户纠正）

- 套作文模板时，占位符 `{doing sth}` / `{sb} {do sth}` 必须填**具体动作**，不能反复填同一个抽象表达（如 `using AI wisely`）。要让「动作 → 结果」因果链闭合。
- 用户原话："别反复填 using AI wisely，这种论据怎么都会用同一个啊，你不是英语四六级备考教练吗"。
- 已据此修正范文库首篇 AI 题作文：② `handing routine tasks to AI`、③ `learning with AI` + `work out the key steps by themselves`、⑤ `setting clear boundaries with AI tools`。
- 以后用户给新题目写范文，先按此准则检查每条论据的占位符是否具体、各条动作是否不同。

## 环境与文档

- 实测环境：Python 3.13.5、Node 22.22.2、npm 10.9.7。
- Vite 8.3.5 要求 Node `^20.19.0 || >=22.12.0`（AGENTS.md 中写的 18+ 偏低，已在新文档中更正）。
- 根目录 `README.md`：项目概览、功能、快速开始、API 概览。
- 根目录 `STARTUP.md`：跨电脑启动指南（环境配置、依赖安装、两种启动模式、数据迁移、常见问题）。
