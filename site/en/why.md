# Why This Plugin Exists (Alternatives Comparison)

For MoviePilot V3 users who also want to search and download non-media items (Linux ISOs, open-source software, documentation, ebooks, archives) using their own Jackett or Prowlarr indexers, existing workflows each come with trade-offs.

**`DirectResourceSearch`** consolidates the scattered `search → copy magnet → switch downloader → change path → remove torrent` workflow into MoviePilot V3 itself—without touching the movie/TV automation pipeline.

## Workflow Comparison

| Approach | How It Works | Pros | Cons |
| --- | --- | --- | --- |
| **Jackett Manual Search** | Search in `:9117` → copy magnet → switch to qB/Transmission and set path manually | Zero extra setup | Two separate UIs; no `infohash` deduplication; poor mobile UX; no auto-remove-keep-files rule |
| **qBittorrent `jackett.py` plugin** | Install community Python search plugin inside qB WebUI | Search right inside qB | Harder to maintain in some Docker images; basic UI; no multi-downloader switcher or tag-isolated cleanup |
| **Prowlarr built-in Search** | Deploy Prowlarr with Download Clients configured | Native push to downloaders | Another service/auth layer to maintain; ops-oriented English-only UI; no HTTP E2EE or Chinese-first sorting |
| **Mobile Apps (e.g., nzb360)** | Configure Torznab and downloader APIs inside a mobile app | Native mobile UX | Often paid or single-platform; requires separate remote access/VPN setup |
| **`DirectResourceSearch`** | Open directly from MoviePilot V3 sidebar or Homepage Dashboard | Reuses MP auth/mobile/reverse-proxy; `infohash` deduplication; Chinese-first & file-type chips; tag-isolated auto-remove (keep files); optional HTTP E2EE; zero telemetry | MoviePilot V3 (`>=3.3.0,<4.0.0`) only; intentionally does not replace media library subscriptions |

## Design Principles

- **Neutral tool**: no bundled indexers, site lists, or rules.
- **Isolated from media library**: tasks stay scoped to the configured tag (default `DIRECT`) and never touch `MOVIEPILOT` tasks.
- **Zero telemetry**: traffic stays strictly between your browser, MoviePilot, indexer backend, and downloader.
