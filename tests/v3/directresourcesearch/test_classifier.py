import os
import sys

PLUGIN_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../plugins.v3/directresourcesearch")
)
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)

from classifier import detect_chinese, detect_file_type, format_bytes


def test_detect_chinese():
    assert detect_chinese("Python 入门教程 中文版 PDF") is True
    assert detect_chinese("Ubuntu Guide CHS") is True
    assert detect_chinese("LibreOffice 简体中文") is True
    assert detect_chinese("Ubuntu 24.04 LTS Desktop amd64") is False
    # Japanese kana without strong CN hint should not be misclassified as Chinese
    assert detect_chinese("テスト映像 1080p") is False


def test_detect_file_type():
    assert detect_file_type("Ubuntu 24.04 LTS desktop.iso", ["4000"])["code"] == "software"
    assert detect_file_type("Python Guide.epub", ["7000"])["code"] == "ebook"
    assert detect_file_type("Sample Manga Vol.1.cbz", ["7030"])["code"] == "comic"
    assert detect_file_type("Classical OST FLAC", ["3000"])["code"] == "audio"
    assert detect_file_type("Open Source Game GOG", ["4050"])["code"] == "game"
    assert detect_file_type("Conference Keynote 1080p.mp4", ["2000"])["code"] == "video"
    assert detect_file_type("Archive Bundle.zip", [])["code"] == "archive"
    assert detect_file_type("Random Unclassified Item", [])["code"] == "other"


def test_format_bytes():
    assert format_bytes(0) == "0 B"
    assert format_bytes(1024) == "1.00 KB"
    assert format_bytes(1024 * 1024) == "1.00 MB"
