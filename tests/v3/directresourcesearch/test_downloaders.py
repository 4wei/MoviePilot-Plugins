import os
import sys

import pytest

PLUGIN_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../plugins.v3/directresourcesearch")
)
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)

from downloaders import (
    create_downloader_client,
    normalize_base_url,
    sanitize_save_path,
    select_completed_removable_hashes,
)


def test_sanitize_save_path_valid():
    assert sanitize_save_path("/downloads/direct") == "/downloads/direct"
    assert sanitize_save_path("/downloads//direct/") == "/downloads/direct"
    assert sanitize_save_path("", "/downloads/direct") == "/downloads/direct"


def test_sanitize_save_path_rejects_traversal_and_control():
    with pytest.raises(ValueError):
        sanitize_save_path("/downloads/../etc/passwd")
    with pytest.raises(ValueError):
        sanitize_save_path("relative/path")
    with pytest.raises(ValueError):
        sanitize_save_path("/downloads/bad\x00path")
    with pytest.raises(ValueError):
        sanitize_save_path("/downloads/bad\npath")


def test_select_completed_removable_hashes_strict_isolation():
    tasks = [
        # Eligible: DIRECT only, 100%, amount_left=0, uploading, limit=0
        {"hash": "aaa", "tags": "DIRECT", "progress": 1.0, "amount_left": 0, "state": "uploading", "seeding_time_limit": 0},
        # Excluded: contains MOVIEPILOT tag
        {"hash": "bbb", "tags": "DIRECT, MOVIEPILOT", "progress": 1.0, "amount_left": 0, "state": "uploading", "seeding_time_limit": 0},
        # Excluded: missing DIRECT tag
        {"hash": "ccc", "tags": "OTHER", "progress": 1.0, "amount_left": 0, "state": "uploading", "seeding_time_limit": 0},
        # Excluded: user requested unlimited seeding (-1)
        {"hash": "ddd", "tags": "DIRECT", "progress": 1.0, "amount_left": 0, "state": "uploading", "seeding_time_limit": -1},
        # Excluded: still downloading
        {"hash": "eee", "tags": "DIRECT", "progress": 0.5, "amount_left": 100, "state": "downloading", "seeding_time_limit": 0},
    ]
    assert select_completed_removable_hashes(tasks, target_tag="DIRECT") == ["aaa"]


def test_create_downloader_client_types():
    qb = create_downloader_client({"type": "qbittorrent", "config": {"host": "127.0.0.1", "port": 8080}})
    tr = create_downloader_client({"type": "transmission", "config": {"host": "127.0.0.1", "port": 9091}})
    assert qb.client_type == "qbittorrent"
    assert tr.client_type == "transmission"
    assert normalize_base_url("localhost", 8085, 8080) == "http://localhost:8085"
    with pytest.raises(ValueError):
        create_downloader_client({"type": "unsupported", "config": {}})
