# Security & Privacy

- Neutral design: no bundled indexers, site lists, or resource links.
- Optional E2EE (`X25519 + HKDF-SHA256 + ChaCha20-Poly1305`) works over plain HTTP.
- No plaintext keywords, magnet links, or API keys in routine logs.
- Auto-remove enforces `delete_files=False` and requires `default_tag` while excluding `MOVIEPILOT`.
- Save paths reject `..` traversal and control characters.
- **Zero Telemetry**: no analytics, usage reporting, or third-party tracking scripts. All traffic stays strictly between your browser, MoviePilot, indexer backend, and downloader.
