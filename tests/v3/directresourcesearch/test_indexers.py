import os
import sys

PLUGIN_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../plugins.v3/directresourcesearch")
)
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)

from indexers import create_indexer_backend, parse_prowlarr_results, parse_torznab_xml


def test_parse_torznab_xml():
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
    </rss>
    """
    rows = parse_torznab_xml(xml, "demo", "DemoIndexer")
    assert len(rows) == 1
    row = rows[0]
    assert row["title"] == "Ubuntu 24.04.1 LTS Desktop amd64"
    assert row["seeders"] == 120
    assert row["leechers"] == 15
    assert row["is_magnet"] is True
    assert row["infohash"] == "0123456789abcdef0123456789abcdef01234567"
    assert row["file_type"] == "software"
    assert row["is_chinese"] is False


def test_parse_prowlarr_results():
    items = [
        {
            "title": "LibreOffice 中文手册 PDF",
            "indexerId": 7,
            "indexer": "ExampleProwlarr",
            "magnetUrl": "magnet:?xt=urn:btih:abcdef0123456789abcdef0123456789abcdef01",
            "size": 15000000,
            "seeders": 25,
            "leechers": 3,
            "publishDate": "2024-10-01T08:00:00Z",
            "categories": [{"id": 7000}],
        }
    ]
    rows = parse_prowlarr_results(items)
    assert len(rows) == 1
    assert rows[0]["site"] == "ExampleProwlarr"
    assert rows[0]["is_chinese"] is True
    assert rows[0]["file_type"] == "ebook"
    assert rows[0]["peers"] == 28


def test_create_indexer_backend():
    j = create_indexer_backend("jackett", "http://jackett:9117", "key")
    p = create_indexer_backend("prowlarr", "http://prowlarr:9696", "key")
    assert j.backend_type == "jackett"
    assert p.backend_type == "prowlarr"
