# 安装与更新

## 兼容性要求

- MoviePilot V3：`>=3.3.0,<4.0.0`
- 已部署的 Jackett 或 Prowlarr（需自行添加并启用索引器）
- 已在 MoviePilot 中启用的 qBittorrent 或 Transmission 下载器

## 在线安装（第三方插件市场）

1. 在 MoviePilot 的 `PLUGIN_MARKET` 或插件市场仓库设置中添加你的 GitHub 仓库 URL。
2. 刷新插件市场，找到 **资源直搜（DirectResourceSearch）** 并安装。
3. 刷新主界面后，在左侧「发现 → 资源搜索」打开页面，点击 **新手向导**（3 步：选索引源 → 选下载器与目录 → 保存并执行环境自检）。
4. （可选）如果你使用 Antigravity / Claude Code / Cursor，可将仓库内的 `skills/direct-resource-search/SKILL.md` 加入你的技能目录，用自然语言进行诊断、搜索与直下。
