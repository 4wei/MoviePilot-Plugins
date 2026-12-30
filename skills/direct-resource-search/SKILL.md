---
name: direct-resource-search
description: Use this skill to guide users through configuring, diagnosing, searching, and safely direct-downloading non-media resources with the DirectResourceSearch MoviePilot V3 plugin (Jackett/Prowlarr + qBittorrent/Transmission).
---

# DirectResourceSearch Skill

Help users set up, troubleshoot, and operate the **`DirectResourceSearch`（资源直搜）** plugin on MoviePilot V3 (`>=3.3.0,<4.0.0`).

## Safety & Compliance Guardrails

1. **Zero bundled sites**: Never suggest hardcoded piracy sites or bundle Jackett/Prowlarr indexer rules. Only query indexers the user has configured in their own Jackett or Prowlarr instance.
2. **Tag isolation**: Automatic removal (`seeding_time_limit=0`, `delete_files=False`) applies **only** to tasks carrying the plugin's configured tag (default `DIRECT`) and never to `MOVIEPILOT` tasks.
3. **No silent destructive deletes**: Never delete local files (`delete_files=True`) without explicit user confirmation in the current conversation.
4. **Zero secret exposure**: Never print, log, or paste API keys, passwords, cookies, or private LAN credentials into issues, docs, or chat logs.

## 3-Step Onboarding Flow

When a user says the plugin is hard to configure or isn't returning results:

1. **Run diagnostics first**:
   - Call MoviePilot's built-in read-only tool `direct_preflight_check` (or ask the user to click **环境自检 / Env Check** in the top bar of **发现 → 资源搜索**).
2. **Fix checks by priority**:
   - **Indexer (`Jackett` / `Prowlarr`)**:
     - Jackett Docker default URL: `http://jackett:9117` (or leave blank to auto-reuse `JackettBridge`).
     - Prowlarr Docker default URL: `http://prowlarr:9696` (requires API Key).
     - Ensure at least one indexer is enabled inside Jackett/Prowlarr itself.
   - **Downloader (`qBittorrent` / `Transmission`)**:
     - Ensure at least one downloader is enabled in MoviePilot settings, then pick it in **设置 → 目标下载器**.
   - **Save path**:
     - Use an absolute path without `..` (e.g., `/downloads/direct`).
     - If `Env Check` warns the path is not visible inside the MoviePilot container, downloads can still be submitted if mounted in the downloader container; mount the same volume in both containers to enable subdirectory browsing.
3. **Verify end-to-end with a safe legal query**:
   - Use `direct_search_resources` with `keyword="Ubuntu"` or `"LibreOffice"`.
   - Use **索引器测速 / Speed Test** in the UI to exclude slow/failing indexers with one click (**保存可用源到设置**).

## Native MoviePilot V3 Agent Tools

When enabled on MoviePilot V3, the plugin automatically registers three tools:

| Tool | Effect | Purpose |
| --- | --- | --- |
| `direct_preflight_check` | Read-only | Inspect MP version, E2EE (`cryptography`), indexer backend, downloader connectivity, and save path status |
| `direct_search_resources` | Read-only | Query user-configured Jackett/Prowlarr indexers, deduplicate by `infohash`, and return sorted top results |
| `direct_download_resource` | Write | Submit a magnet/torrent URL directly to the configured downloader with `default_tag` (isolated from MP media library) |
