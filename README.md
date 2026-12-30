# MoviePilot-Plugins

[English](./README_EN.md) | [文档站点](https://4wei.github.io/MoviePilot-Plugins/)

[![CI](https://github.com/4wei/MoviePilot-Plugins/actions/workflows/ci.yml/badge.svg)](https://github.com/4wei/MoviePilot-Plugins/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/4wei/MoviePilot-Plugins?label=release)](https://github.com/4wei/MoviePilot-Plugins/releases)
[![Downloads](https://img.shields.io/github/downloads/4wei/MoviePilot-Plugins/total?label=downloads)](https://github.com/4wei/MoviePilot-Plugins/releases)
[![License](https://img.shields.io/github/license/4wei/MoviePilot-Plugins)](./LICENSE)
[![MoviePilot](https://img.shields.io/badge/MoviePilot-V3%20%28%3E%3D3.3.0%2C%3C4.0.0%29-blue)](https://github.com/jxxghp/MoviePilot)

基于 MoviePilot V3 规范维护的第三方插件仓库。

当前包含插件：**`DirectResourceSearch`（资源直搜）** — 为 MoviePilot 增加一个独立的侧栏搜索入口，用于检索用户自行配置的 Jackett 或 Prowlarr 索引器，并将任务直接推送到 qBittorrent 或 Transmission。

> 本仓库不内置任何索引器源、站点列表或资源链接，也不附带绕过认证或访问控制的逻辑。检索结果完全取决于用户在自己部署的 Jackett / Prowlarr 中已启用的源。

---

## DirectResourceSearch（资源直搜）

### 界面预览（脱敏示例数据）

| 资源搜索（中文优先 + 类型筛选 + E2EE） | 下载管理（多实例 + 移种留文件） |
| --- | --- |
| ![资源搜索界面](./site/public/images/search-demo.png) | ![下载管理界面](./site/public/images/downloads-demo.png) |

| 页面内设置（数据源 / 下载器 / 安全一站式配置） |
| --- |
| ![页面内设置界面](./site/public/images/settings-demo.png) |

#### 手机端 H5 预览（`v2.4.0` 双行卡片 + 容器自适应）

| 首页仪表板卡片 | 手机端资源搜索（双行卡片） | 手机端下载管理（双行卡片） |
| --- | --- | --- |
| ![手机端仪表板卡片](./site/public/images/mobile-dashboard-demo.png) | ![手机端资源搜索界面](./site/public/images/mobile-search-demo.png) | ![手机端下载管理界面](./site/public/images/mobile-downloads-demo.png) |

### 它解决什么问题

MoviePilot 默认流程面向“先识别 TMDB 影视信息 → 再搜种 → 自动整理入库”。对于软件镜像、电子书、文档、音频、压缩包等非影视内容，或者只想把某个任务直接下载到指定目录、不触发自动整理与清理的场景，该流程并不顺手。

本插件提供一个与影视库完全隔离的独立入口：

- 在左侧导航栏「发现」下增加「资源搜索」页面（Vue 3 Module Federation）；
- 直接查询用户自己配置的 Jackett（Torznab）或 Prowlarr（API v1）索引器，按 `infohash` 去重并按做种数/体积/时间排序；
- 直接提交到用户指定的 qBittorrent 或 Transmission 实例与目录，不进入 MoviePilot 的重命名、刮削、字幕或清理流程；
- 页面内提供任务进度查看、暂停/恢复/汇报/查看文件列表，以及可选的「完成后自动移种留文件」规则；
- 支持可选的应用层端到端加密（X25519 + HKDF-SHA256 + ChaCha20-Poly1305），在纯 HTTP 内网环境下避免搜索词与下载链接以明文传输；
- 内置 **3 步新手配置向导**（一键填入 Jackett/Prowlarr 默认地址、选择下载器与目录、保存并实时自检）；
- 注册 **3 个 MoviePilot V3 原生智能体工具**（`direct_preflight_check`、`direct_search_resources`、`direct_download_resource`），并随仓提供 [skills/direct-resource-search/SKILL.md](./skills/direct-resource-search/SKILL.md) 供 Antigravity / Claude Code / Cursor 等 AI 工具复用；
- 提供 **首页仪表板卡片**（`./Dashboard`），方便手机端与桌面端第一屏查看状态并一键直达；方案对比与设计初衷见 [设计初衷与对比](https://4wei.github.io/MoviePilot-Plugins/why)。

### 它不做什么

- 不替代 MoviePilot 原有的影视搜索、订阅与自动入库流程；
- 不内置任何 Jackett / Prowlarr 索引器配置或站点推荐列表；
- 不提供资源托管、代理加速或任何受版权保护内容的链接；
- 不修改或删除未带有本插件指定标签（默认 `DIRECT`）的下载任务。

### 兼容性

| 项目 | 说明 |
| --- | --- |
| MoviePilot 版本 | V3（`>=3.3.0,<4.0.0`） |
| 索引源 | Jackett（Torznab XML）、Prowlarr（v1 REST API） |
| 下载器 | qBittorrent（WebUI API v2）、Transmission（RPC） |
| 额外 Python 依赖 | 无（复用宿主自带的 `cryptography`，缺失时自动降级为普通请求） |
| 界面语言 | 中文（`zh-CN`）/ English（`en-US`） |

### 安装方式

#### 方式一：第三方插件市场在线安装（推荐）

在 MoviePilot 环境变量 `PLUGIN_MARKET`（或界面「插件市场 → 仓库设置」）中加入本仓库地址：

```text
https://github.com/4wei/MoviePilot-Plugins
```

刷新插件市场后安装 **资源直搜（DirectResourceSearch）** 即可。

#### 方式二：本地插件目录安装

将 `plugins.v3/directresourcesearch` 目录复制到你的 `PLUGIN_LOCAL_REPO_PATHS` 下，并合并 `package.v3.json` 中对应的条目，然后在 MoviePilot 中重新加载插件。

### 主要配置项

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `indexer_backend` | `jackett` | `jackett` 或 `prowlarr` |
| `jackett_host` / `jackett_api_key` | 空 | Jackett 地址与 API Key（留空时兼容自动复用 `JackettBridge`） |
| `prowlarr_host` / `prowlarr_api_key` | 空 | Prowlarr 地址与 API Key |
| `downloader_name` | 空 | MoviePilot 已启用的下载器实例名（留空自动选择默认实例） |
| `default_save_path` | `/downloads/direct` | 默认下载目录 |
| `preset_save_paths` | `["/downloads/direct"]` | 页面弹窗可选的常用目录列表 |
| `default_tag` | `DIRECT` | 推送给下载器的任务标签 |
| `default_seeding_limit` | `0` | 做种时间限制（分钟），`0`=下完即移种留文件，`-1`=不限 |
| `auto_remove_completed` | `true` | 定时移出已完成且带本插件标签的任务（强制保留文件） |
| `enable_e2ee` | `true` | 启用 X25519 + ChaCha20-Poly1305 应用层端到端加密 |
| `prefer_chinese_default` | `true` | 默认开启中文结果优先排序 |

### 常见问题

- **提示默认保存路径在 MoviePilot 容器内不可见**：如果目标路径只挂载在下载器容器里，依然可以正常提交下载；如需在插件弹窗中浏览子目录，请为 MoviePilot 与下载器挂载相同卷。
- **安装后不知道是否配置正确**：打开左侧「资源搜索」页面，点击顶部 **环境自检**，可逐项检查版本、加密库、索引源连通性、下载器连通性与路径状态。

### 隐私承诺（不收集任何数据）

- 本插件**不包含任何遥测（Telemetry）、埋点、统计上报或第三方追踪脚本**；
- 不向作者服务器或任何外部服务上传你的搜索关键词、下载链接、任务列表、配置信息或 API Key；
- 全部网络请求仅发生在 **你的浏览器 ↔ 你的 MoviePilot ↔ 你自配的 Jackett/Prowlarr 与下载器** 之间。

### 反馈与建议

- 遇到 Bug 或报错：提交 [Bug Report](https://github.com/4wei/MoviePilot-Plugins/issues/new?template=bug_report.yml)（请勿粘贴 API Key 或私密 IP）；
- 功能建议或改进意见：提交 [Feature Request](https://github.com/4wei/MoviePilot-Plugins/issues/new?template=feature_request.yml)；
- 配置答疑与使用交流：前往 [GitHub Discussions](https://github.com/4wei/MoviePilot-Plugins/discussions)。

### 许可证

[GPL-3.0](./LICENSE)，与 MoviePilot 主仓库保持一致。详见 [SECURITY.md](./SECURITY.md) 与 [CONTRIBUTING.md](./CONTRIBUTING.md)。
