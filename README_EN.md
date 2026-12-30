# MoviePilot-Plugins

[中文](./README.md) | [Docs](https://4wei.github.io/MoviePilot-Plugins/en/)

[![CI](https://github.com/4wei/MoviePilot-Plugins/actions/workflows/ci.yml/badge.svg)](https://github.com/4wei/MoviePilot-Plugins/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/4wei/MoviePilot-Plugins?label=release)](https://github.com/4wei/MoviePilot-Plugins/releases)
[![Downloads](https://img.shields.io/github/downloads/4wei/MoviePilot-Plugins/total?label=downloads)](https://github.com/4wei/MoviePilot-Plugins/releases)
[![License](https://img.shields.io/github/license/4wei/MoviePilot-Plugins)](./LICENSE)
[![MoviePilot](https://img.shields.io/badge/MoviePilot-V3%20%28%3E%3D3.3.0%2C%3C4.0.0%29-blue)](https://github.com/jxxghp/MoviePilot-Plugins)

Third-party plugin repository following the MoviePilot V3 specification.

Currently includes **`DirectResourceSearch`** — a standalone sidebar page for MoviePilot V3 that queries user-configured Jackett or Prowlarr indexers and sends selected tasks directly to qBittorrent or Transmission, completely isolated from the media library pipeline.

> No indexers, site lists, or resource links are bundled in this repository. Search results come solely from the indexers you configure in your own Jackett or Prowlarr instance.

---

## DirectResourceSearch

### Screenshots (Sanitized Demo Data)

| Search (Chinese Priority + Type Filters + E2EE) | Downloads (Multi-Instance + Keep Files) |
| --- | --- |
| ![Search UI](./site/public/images/search-demo.png) | ![Downloads UI](./site/public/images/downloads-demo.png) |

| Integrated Settings (Indexer / Downloader / Security) |
| --- |
| ![Settings UI](./site/public/images/settings-demo.png) |

#### Mobile H5 Preview (`v2.4.0` Two-Row Cards + Container Queries)

| Homepage Dashboard | Mobile Search (Two-Row Cards) | Mobile Downloads (Two-Row Cards) |
| --- | --- | --- |
| ![Mobile Dashboard Widget](./site/public/images/mobile-dashboard-demo.png) | ![Mobile Search UI](./site/public/images/mobile-search-demo.png) | ![Mobile Downloads UI](./site/public/images/mobile-downloads-demo.png) |

### What Problem It Solves

MoviePilot's default workflow is built around TMDB media matching, downloading, renaming, and library organization. For non-media items (such as Linux ISOs, open-source software, documentation, ebooks, or archives), or when you simply want a download placed in a chosen folder without automated post-processing, a separate direct workflow is often more convenient.

Key capabilities:

- Adds a standalone **Search** page under Discovery in the sidebar (Vue 3 Module Federation);
- Queries your own **Jackett** (Torznab XML) or **Prowlarr** (API v1) indexers, deduplicates by `infohash`, and sorts by seeders, size, or publish date;
- Sends tasks directly to a selected **qBittorrent** or **Transmission** instance and path without entering MoviePilot's rename, scrape, subtitle, or cleanup pipelines;
- Includes a task management tab (progress, speeds, pause/resume/reannounce, file list, remove-keep-files) and optional tag-scoped auto-remove after completion;
- Supports optional application-layer E2EE (`X25519 + HKDF-SHA256 + ChaCha20-Poly1305`) so keywords and download URLs are not sent in plaintext over plain HTTP LAN connections;
- Built-in **Environment Check** and **Indexer Speed Test** dialogs using safe public probe keywords (default: `ubuntu`);
- Built-in **3-Step Setup Wizard** for fast first-time configuration;
- Registers **3 native MoviePilot V3 Agent tools** (`direct_preflight_check`, `direct_search_resources`, `direct_download_resource`) plus an optional Agent Skill package at [skills/direct-resource-search/SKILL.md](./skills/direct-resource-search/SKILL.md);
- Includes a **Homepage Dashboard widget** (`./Dashboard`) for quick mobile/desktop access; see [Why & Comparison](https://4wei.github.io/MoviePilot-Plugins/en/why).

### What It Does Not Do

- Does not replace MoviePilot's built-in movie/TV search, subscription, or library organization;
- Does not bundle or recommend any Jackett/Prowlarr indexers or sites;
- Does not host files, proxy downloads, or provide links to copyrighted content;
- Does not touch or remove downloader tasks that lack the plugin's configured tag (default: `DIRECT`) or carry the `MOVIEPILOT` tag.

### Compatibility

| Item | Details |
| --- | --- |
| MoviePilot Version | V3 (`>=3.3.0,<4.0.0`) |
| Indexer Backends | Jackett (Torznab XML), Prowlarr (API v1) |
| Downloaders | qBittorrent (WebUI API v2), Transmission (RPC) |
| Extra Python Deps | None (reuses host `cryptography` when available) |
| UI Languages | `zh-CN` / `en-US` |

### Installation

#### Option 1: Third-party Plugin Market (Recommended)

Add this repository URL to MoviePilot's `PLUGIN_MARKET` environment variable (or Market Settings UI):

```text
https://github.com/4wei/MoviePilot-Plugins
```

Refresh the marketplace and install **DirectResourceSearch**.

#### Option 2: Local Plugin Repository

Copy `plugins.v3/directresourcesearch` into your `PLUGIN_LOCAL_REPO_PATHS` directory, merge the matching entry from `package.v3.json`, and reload plugins inside MoviePilot.

### Privacy Guarantee (Zero Telemetry)

- This plugin contains **no telemetry, analytics, usage reporting, or third-party tracking scripts**;
- It never sends your search keywords, download URLs, task lists, settings, or API keys to the author or any external server;
- All requests stay strictly between **your browser ↔ your MoviePilot ↔ your own Jackett/Prowlarr and downloader instances**.

### Feedback & Support

- Found a bug: open a [Bug Report](https://github.com/4wei/MoviePilot-Plugins/issues/new?template=bug_report.yml) (never paste API keys or private IPs);
- Suggest a feature: open a [Feature Request](https://github.com/4wei/MoviePilot-Plugins/issues/new?template=feature_request.yml);
- Questions & discussion: join [GitHub Discussions](https://github.com/4wei/MoviePilot-Plugins/discussions).

### License

[GPL-3.0](./LICENSE), matching the main MoviePilot repository. See [SECURITY.md](./SECURITY.md) and [CONTRIBUTING.md](./CONTRIBUTING.md).
