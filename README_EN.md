# MoviePilot-Plugins

[中文](./README.md) | [Docs](https://4wei.github.io/MoviePilot-Plugins/en/)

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

### What Problem It Solves

MoviePilot's default workflow is built around TMDB media matching, downloading, renaming, and library organization. For non-media items (such as Linux ISOs, open-source software, documentation, ebooks, or archives), or when you simply want a download placed in a chosen folder without automated post-processing, a separate direct workflow is often more convenient.

Key capabilities:

- Adds a standalone **Search** page under Discovery in the sidebar (Vue 3 Module Federation);
- Queries your own **Jackett** (Torznab XML) or **Prowlarr** (API v1) indexers, deduplicates by `infohash`, and sorts by seeders, size, or publish date;
- Sends tasks directly to a selected **qBittorrent** or **Transmission** instance and path without entering MoviePilot's rename, scrape, subtitle, or cleanup pipelines;
- Includes a task management tab (progress, speeds, pause/resume/reannounce, file list, remove-keep-files) and optional tag-scoped auto-remove after completion;
- Supports optional application-layer E2EE (`X25519 + HKDF-SHA256 + ChaCha20-Poly1305`) so keywords and download URLs are not sent in plaintext over plain HTTP LAN connections;
- Built-in **Environment Check** and **Indexer Speed Test** dialogs using safe public probe keywords (default: `ubuntu`).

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

### License

[GPL-3.0](./LICENSE), matching the main MoviePilot repository. See [SECURITY.md](./SECURITY.md) and [CONTRIBUTING.md](./CONTRIBUTING.md).
