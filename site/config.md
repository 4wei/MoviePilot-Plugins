# 配置说明

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `indexer_backend` | `jackett` | 选择 `jackett` 或 `prowlarr` |
| `jackett_host` / `jackett_api_key` | 空 | 留空时兼容复用 `JackettBridge` |
| `prowlarr_host` / `prowlarr_api_key` | 空 | Prowlarr 地址与 API Key |
| `downloader_name` | 空 | 留空时自动选择 MoviePilot 默认下载器 |
| `default_save_path` | `/downloads/direct` | 默认下载目录（须为绝对路径且不含 `..`） |
| `preset_save_paths` | `["/downloads/direct"]` | 常用目录预设列表 |
| `default_tag` | `DIRECT` | 任务隔离标签 |
| `default_seeding_limit` | `0` | `0`=下完即移种留文件，`-1`=不限 |
| `auto_remove_completed` | `true` | 完成后自动移种留文件 |
| `enable_e2ee` | `true` | 启用 X25519 + ChaCha20-Poly1305 |
| `prefer_chinese_default` | `true` | 默认中文优先排序 |
