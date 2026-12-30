---
layout: home
hero:
  name: DirectResourceSearch
  text: MoviePilot V3 资源直搜插件
  tagline: 中立对接用户自配的 Jackett / Prowlarr，直推 qBittorrent / Transmission，与影视整理链完全隔离。
  actions:
    - theme: brand
      text: 快速安装
      link: /install
    - theme: alt
      text: 安全与隐私
      link: /security
features:
  - title: 独立侧栏页面
    details: 基于 Vue 3 Module Federation，在左侧菜单提供独立搜索与任务管理页面，支持中文与英文切换。
  - title: 双索引源 / 双下载器
    details: 支持 Jackett 与 Prowlarr，不内置任何站点源；支持 qBittorrent 与 Transmission 多实例选择。
  - title: 标签隔离与移种留文件
    details: 自动移种规则仅作用于带本插件标签且不含 MOVIEPILOT 标签的已完成任务，强制保留磁盘文件。
  - title: 应用层端到端加密
    details: 可选启用 X25519 + HKDF-SHA256 + ChaCha20-Poly1305，纯 HTTP 内网环境同样有效。
---

## 界面预览（脱敏示例数据）

### 资源搜索

![资源搜索界面](/images/search-demo.png)

### 下载管理

![下载管理界面](/images/downloads-demo.png)

### 页面内设置（数据源 / 下载器 / 安全）

![页面内设置界面](/images/settings-demo.png)

### 手机端 H5 预览（`v2.4.0` 双行卡片 + 容器自适应）

| 首页仪表板卡片 | 手机端资源搜索（双行卡片） | 手机端下载管理（双行卡片） |
| --- | --- | --- |
| ![手机端仪表板卡片](/images/mobile-dashboard-demo.png) | ![手机端资源搜索界面](/images/mobile-search-demo.png) | ![手机端下载管理界面](/images/mobile-downloads-demo.png) |

## 反馈与交流

- **隐私承诺**：本插件不收集任何用户数据、不包含任何遥测或外部上报逻辑。
- **问题反馈**：[提交 Bug Report](https://github.com/4wei/MoviePilot-Plugins/issues/new?template=bug_report.yml)
- **功能建议**：[提交 Feature Request](https://github.com/4wei/MoviePilot-Plugins/issues/new?template=feature_request.yml)
- **使用交流**：[GitHub Discussions](https://github.com/4wei/MoviePilot-Plugins/discussions)
