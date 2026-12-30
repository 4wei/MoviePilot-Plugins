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
