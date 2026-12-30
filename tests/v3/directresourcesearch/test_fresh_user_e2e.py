import base64
import http.server
import json
import os
import sys
import threading
import types
import urllib.parse

import pytest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
PLUGIN_DIR = os.path.join(REPO_ROOT, "plugins.v3/directresourcesearch")
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)

# Stub minimal MoviePilot host modules so DirectResourceSearch can be imported standalone
def _install_mp_stubs(fake_downloaders):
    app_mod = types.ModuleType("app")
    log_mod = types.ModuleType("app.log")

    class _Logger:
        def info(self, *a, **k):
            pass

        def warn(self, *a, **k):
            pass

        def error(self, *a, **k):
            pass

    log_mod.logger = _Logger()

    plugins_mod = types.ModuleType("app.plugins")

    class _PluginBase:
        def __init__(self):
            self._saved = {}

        def get_config(self, plugin_id=None):
            return {}

        def update_config(self, cfg):
            self._saved = dict(cfg)

    plugins_mod._PluginBase = _PluginBase

    db_mod = types.ModuleType("app.db")
    sys_cfg_mod = types.ModuleType("app.db.systemconfig_oper")

    class _SystemConfigOper:
        def get(self, key):
            if key == "Downloaders":
                return fake_downloaders
            return None

    sys_cfg_mod.SystemConfigOper = _SystemConfigOper

    schemas_mod = types.ModuleType("app.schemas")
    types_mod = types.ModuleType("app.schemas.types")

    class _SystemConfigKey:
        Downloaders = "Downloaders"

    types_mod.SystemConfigKey = _SystemConfigKey

    ver_mod = types.ModuleType("version")
    ver_mod.APP_VERSION = "v3.4.0"

    sys.modules["app"] = app_mod
    sys.modules["app.log"] = log_mod
    sys.modules["app.plugins"] = plugins_mod
    sys.modules["app.db"] = db_mod
    sys.modules["app.db.systemconfig_oper"] = sys_cfg_mod
    sys.modules["app.schemas"] = schemas_mod
    sys.modules["app.schemas.types"] = types_mod
    sys.modules["version"] = ver_mod


class _MockState:
    def __init__(self):
        self.deleted_calls = []
        self.added_calls = []
        self.torrents = [
            {
                "hash": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
                "name": "Ubuntu 24.04.1 LTS Desktop",
                "state": "uploading",
                "progress": 1.0,
                "amount_left": 0,
                "size": 6200000000,
                "dlspeed": 0,
                "upspeed": 1000,
                "eta": 0,
                "ratio": 0.1,
                "seeding_time": 10,
                "seeding_time_limit": 0,
                "tags": "DIRECT",
                "save_path": "/downloads/direct",
                "content_path": "/downloads/direct/ubuntu.iso",
                "num_seeds": 50,
                "num_leechs": 2,
                "added_on": 1700000002,
            },
            {
                "hash": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
                "name": "Protected Media Task",
                "state": "uploading",
                "progress": 1.0,
                "amount_left": 0,
                "size": 8000000000,
                "dlspeed": 0,
                "upspeed": 2000,
                "eta": 0,
                "ratio": 1.0,
                "seeding_time": 500,
                "seeding_time_limit": 0,
                "tags": "MOVIEPILOT",
                "save_path": "/downloads",
                "content_path": "/downloads/movie.mkv",
                "num_seeds": 10,
                "num_leechs": 0,
                "added_on": 1700000001,
            },
        ]


def _start_mock_server(state: _MockState):
    class _Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            qs = urllib.parse.parse_qs(parsed.query)
            if parsed.path.endswith("/torznab/api"):
                if qs.get("t", [""])[0] == "indexers":
                    xml = """<?xml version="1.0"?><indexers><indexer id="demo"><title>DemoIndexer</title></indexer></indexers>"""
                else:
                    xml = """<?xml version="1.0" encoding="UTF-8"?>
                    <rss version="2.0" xmlns:torznab="http://torznab.com/schemas/2015/feed">
                      <channel>
                        <item>
                          <title>Ubuntu 24.04.1 LTS Desktop amd64</title>
                          <link>magnet:?xt=urn:btih:0123456789abcdef0123456789abcdef01234567</link>
                          <size>6200000000</size>
                          <pubDate>Tue, 27 Aug 2024 12:00:00 +0000</pubDate>
                          <torznab:attr name="category" value="4000" />
                          <torznab:attr name="seeders" value="120" />
                          <torznab:attr name="peers" value="135" />
                        </item>
                      </channel>
                    </rss>"""
                self.send_response(200)
                self.send_header("Content-Type", "application/xml")
                self.end_headers()
                self.wfile.write(xml.encode("utf-8"))
                return
            if parsed.path == "/api/v2/app/version":
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"v4.6.7")
                return
            if parsed.path == "/api/v2/transfer/info":
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"dl_info_speed": 0, "up_info_speed": 3000, "connection_status": "connected"}).encode())
                return
            if parsed.path == "/api/v2/torrents/info":
                tag = qs.get("tag", [""])[0]
                rows = state.torrents
                if tag and tag.upper() != "ALL":
                    rows = [t for t in rows if tag in [x.strip() for x in t["tags"].split(",")]]
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(rows).encode())
                return
            self.send_response(404)
            self.end_headers()

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length).decode("utf-8", errors="replace")
            form = urllib.parse.parse_qs(body)
            if self.path == "/api/v2/auth/login":
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"Ok.")
                return
            if self.path == "/api/v2/torrents/add":
                state.added_calls.append(form)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"Ok.")
                return
            if self.path == "/api/v2/torrents/delete":
                state.deleted_calls.append(form)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"Ok.")
                return
            self.send_response(404)
            self.end_headers()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def test_package_metadata_and_dist_assets():
    with open(os.path.join(REPO_ROOT, "package.v3.json"), "r", encoding="utf-8") as f:
        pkg = json.load(f)
    meta = pkg["DirectResourceSearch"]
    assert meta["version"] == "2.3.0"
    assert meta["system_version"] == ">=3.3.0,<4.0.0"
    assert os.path.isfile(os.path.join(PLUGIN_DIR, "dist/assets/remoteEntry.js"))
    skill_path = os.path.join(REPO_ROOT, "skills/direct-resource-search/SKILL.md")
    assert os.path.isfile(skill_path)
    with open(skill_path, "r", encoding="utf-8") as sf:
        skill_text = sf.read()
    assert "name: direct-resource-search" in skill_text
    assert "direct_preflight_check" in skill_text


def test_fresh_user_full_e2e_and_security_guards():
    state = _MockState()
    server, port = _start_mock_server(state)
    try:
        _install_mp_stubs([
            {
                "name": "LocalQB",
                "type": "qbittorrent",
                "enabled": True,
                "default": True,
                "config": {"host": "127.0.0.1", "port": port, "username": "admin", "password": "pw"},
            }
        ])
        import importlib

        mod = importlib.import_module("__init__")
        importlib.reload(mod)
        plugin = mod.DirectResourceSearch()
        assert plugin.plugin_version == "2.3.0"

        # 1. Fresh empty user -> preflight flags missing indexer config
        plugin.init_plugin({})
        pre1 = plugin.api_preflight()["data"]
        idx_check = next(c for c in pre1["checks"] if c["id"] == "indexer")
        assert idx_check["status"] == "error"

        # 2. User saves config through in-page API
        save_res = plugin.api_save_config(
            {
                "enabled": True,
                "indexer_backend": "jackett",
                "jackett_host": f"http://127.0.0.1:{port}",
                "jackett_api_key": "test-secret-key-12345",
                "default_save_path": "/downloads/direct",
                "base_root": "/downloads",
                "default_tag": "DIRECT",
                "enable_e2ee": True,
            }
        )
        assert save_res["success"] is True

        # 3. API key MUST be masked in GET /config
        cfg_resp = plugin.api_get_config()["data"]
        assert cfg_resp["jackett_api_key"] == "********"
        assert cfg_resp["jackett_api_key_set"] is True

        # 4. Preflight now reports indexer + downloader OK
        pre2 = plugin.api_preflight()["data"]
        assert next(c for c in pre2["checks"] if c["id"] == "indexer")["status"] == "ok"
        assert next(c for c in pre2["checks"] if c["id"] == "downloader")["status"] == "ok"

        # 4b. Homepage dashboard metadata contract
        dmeta = plugin.get_dashboard_meta()
        assert dmeta and dmeta[0]["key"] == "direct_search"
        dcols, dattrs, dschema = plugin.get_dashboard("direct_search")
        assert dcols["cols"] == 12
        assert dattrs["title"] == "资源直搜"
        assert dschema is None

        # 5. Encrypted search works (with E2EE round-trip)
        pub = plugin.api_crypto_pubkey()["data"]["pubkey"]
        from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
        from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
        from cryptography.hazmat.primitives.hashes import SHA256
        from cryptography.hazmat.primitives.kdf.hkdf import HKDF
        from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

        def _enc(obj):
            cp = X25519PrivateKey.generate()
            cp_raw = cp.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
            shared = cp.exchange(X25519PublicKey.from_public_bytes(base64.b64decode(pub)))
            key = HKDF(algorithm=SHA256(), length=32, salt=None, info=b"drs-e2ee-v1").derive(shared)
            nonce = os.urandom(12)
            ct = ChaCha20Poly1305(key).encrypt(nonce, json.dumps(obj).encode("utf-8"), None)
            return key, {
                "enc": 1,
                "client_pub": base64.b64encode(cp_raw).decode("ascii"),
                "nonce": base64.b64encode(nonce).decode("ascii"),
                "ciphertext": base64.b64encode(ct).decode("ascii"),
            }

        def _dec(key, resp):
            plain = ChaCha20Poly1305(key).decrypt(
                base64.b64decode(resp["nonce"]), base64.b64decode(resp["ciphertext"]), None
            )
            return json.loads(plain.decode("utf-8"))

        sk, env = _enc({"keyword": "Ubuntu"})
        s_resp = _dec(sk, plugin.api_search(env))
        assert s_resp["success"] is True
        assert s_resp["count"] == 1
        assert s_resp["results"][0]["title"] == "Ubuntu 24.04.1 LTS Desktop amd64"

        # 6. Auto-remove keeps files & ONLY touches DIRECT task (never MOVIEPILOT)
        cln = plugin.cleanup_completed_direct_tasks()
        assert cln["removed"] == 1
        assert len(state.deleted_calls) == 1
        assert state.deleted_calls[0]["hashes"] == ["aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"]
        assert state.deleted_calls[0]["deleteFiles"] == ["false"]

        # 7. Security guards
        assert plugin.api_save_config({"jackett_host": "file:///etc/passwd"})["success"] is False
        assert plugin.api_download({"url": "file:///etc/passwd"})["success"] is False
        assert plugin.api_downloader_action({"action": "delete", "hashes": ["aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"], "delete_files": True})["success"] is False
        assert plugin.api_downloader_action({"action": "pause", "hashes": ["bad|hash"]})["success"] is False
        assert plugin.api_search({"keyword": "a" * 201})["success"] is False

        from indexers import parse_torznab_xml, redact_secrets

        with pytest.raises(ValueError):
            parse_torznab_xml('<!DOCTYPE foo [<!ENTITY xxe "bar">]><rss/>', "x", "X")
        assert "secret123" not in redact_secrets("http://host/api?apikey=secret123&t=search")
    finally:
        server.shutdown()
        server.server_close()
