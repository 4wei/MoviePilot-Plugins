# Security Policy / 安全说明

## 隐私与安全设计

`DirectResourceSearch`（资源直搜）在设计上遵循最小权限与本地优先原则：

1. **应用层端到端加密（E2EE）**
   - 前端与插件后端之间可选启用 X25519 临时密钥协商 + HKDF-SHA256 + ChaCha20-Poly1305 信封加密。
   - 纯 JS 与 Python `cryptography` 实现，在纯 HTTP 内网环境下同样有效（不依赖浏览器 `crypto.subtle`）。
   - 每次插件加载/重载会自动轮换服务端临时 X25519 密钥对。
2. **日志零明文**
   - 搜索关键词、磁力链接、种子地址、API Key 和密码不会写入插件常规日志。
3. **下载任务安全隔离**
   - 自动移种（仅删任务、保留文件）强制使用 `delete_files=False`，并且**双重校验标签**：必须包含本插件配置的 `default_tag`（默认 `DIRECT`），且不包含 `MOVIEPILOT` 标签。
   - 不会触碰用户其他手动任务或 MoviePilot 影视自动化任务。
4. **路径安全校验**
   - 提交到下载器的 `save_path` 会校验并拒绝 `..` 目录穿越、空字节及控制字符。
5. **中立与合规**
   - 本仓库不内置任何索引器源、不附带站点规则、不提供任何受版权保护内容的链接。
6. **零数据收集（Zero Telemetry）**
   - 插件不包含任何遥测、埋点、错误上报或外部统计 SDK。
   - 不向作者或任何第三方服务器传输搜索关键词、下载链接、任务信息、目录路径或 API Key。
   - 所有流量仅在你自己的 MoviePilot、索引源（Jackett/Prowlarr）与下载器（qBittorrent/Transmission）之间流转。

## 漏洞上报 / Reporting a Vulnerability

如果发现安全漏洞（例如加密实现缺陷、路径穿越、越权删除任务等），请勿在公开 Issue 中直接披露可利用细节。请通过 GitHub Security Advisories 私密上报，并附上复现步骤与受影响版本号。
