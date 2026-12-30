# Installation

- MoviePilot V3: `>=3.3.0,<4.0.0`
- User-configured Jackett or Prowlarr instance
- Enabled qBittorrent or Transmission downloader in MoviePilot

Add your repository URL to `PLUGIN_MARKET`, refresh the marketplace, install **DirectResourceSearch**, enable it, and click **Setup Wizard** in the sidebar page (3 steps: indexer backend → downloader & path → save & live check).

For AI agent users (Antigravity / Claude Code / Cursor), an optional skill package is included at `skills/direct-resource-search/SKILL.md`, and the plugin registers `direct_preflight_check`, `direct_search_resources`, and `direct_download_resource` natively inside MoviePilot V3.
