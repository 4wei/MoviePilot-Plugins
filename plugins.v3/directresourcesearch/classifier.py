# -*- coding: utf-8 -*-
"""
资源语言识别与文件类型分类模块。

基于标题特征与 Torznab 标准分类 ID 进行本地启发式判定，不依赖任何特定站点名称。
"""

import re
from typing import Any, Dict, List

_HANZI_RE = re.compile(r"[\u4e00-\u9fff]")
_KANA_RE = re.compile(r"[\u3040-\u309f\u30a0-\u30ff]")
_STRONG_CN_RE = re.compile(
    r"中文|中字|简中|繁中|简体|繁体|汉化|漢化|嵌字|国语|粤语|双语|字幕|单行本|單行本|全集|合集|完结|"
    r"第\s*\d+\s*[卷话集季期]|(?<![a-z])(chs|cht|gb|big5|chinese|sc|tc)(?![a-z])",
    re.IGNORECASE,
)
_COMIC_TITLE_RE = re.compile(
    r"漫画|漫畫|单行本|單行本|汉化|漢化|manga|comic|doujin|cbz|cbr|"
    r"(\.(zip|rar|7z)\b.*(vol\.?\s*\d+|ch\.?\s*\d+|第\s*\d+\s*卷|漫画|manga|comic))",
    re.IGNORECASE,
)
_VIDEO_TITLE_RE = re.compile(
    r"\.(mp4|mkv|avi|mov|wmv|flv|ts|m2ts|rmvb|webm)\b|"
    r"\b(2160p|1080p|720p|4k|uhd|hevc|x264|x265|h264|h265|web-dl|webrip|bluray|bdrip|remux|hdr|dv|av1)\b",
    re.IGNORECASE,
)
_EBOOK_TITLE_RE = re.compile(
    r"\.(epub|pdf|azw3|mobi|djvu|txt)\b|\b(ebook|e-book|epub|pdf|azw3|mobi)\b|电子书|電子書|教材",
    re.IGNORECASE,
)
_AUDIO_TITLE_RE = re.compile(
    r"\.(flac|mp3|wav|aac|m4a|m4b|ogg|ape|dsd)\b|\b(flac|mp3|320kbps|lossless|audiobook|ost|soundtrack|discography)\b|有声书|无损",
    re.IGNORECASE,
)
_SOFTWARE_TITLE_RE = re.compile(
    r"\.(exe|msi|dmg|pkg|apk|deb|rpm|appimage)\b|"
    r"\b(x64|x86|win64|macos|linux|portable|multilingual|ubuntu|debian|fedora|libreoffice|python|windows\s*1[01])\b|"
    r"软件|绿色版",
    re.IGNORECASE,
)
_GAME_TITLE_RE = re.compile(
    r"\b(repack|gog|nsp|xci|nsz|ps4|ps5|switch|rom|pc\s*game)\b|游戏|遊戲|免安装",
    re.IGNORECASE,
)
_ARCHIVE_TITLE_RE = re.compile(r"\.(zip|rar|7z|tar\.gz|tgz|iso)\b|\b(zip|rar|7z|iso)\b|合集|打包", re.IGNORECASE)

FILE_TYPE_LABELS_ZH: Dict[str, str] = {
    "video": "视频",
    "comic": "漫画/ZIP",
    "ebook": "电子书",
    "audio": "音频",
    "software": "软件",
    "game": "游戏",
    "archive": "压缩包",
    "other": "其他",
}


def detect_chinese(title: str) -> bool:
    """判断资源标题是否包含中文特征（排除纯日文假名标题）。"""
    if not title:
        return False
    if _STRONG_CN_RE.search(title):
        return True
    if _HANZI_RE.search(title) and not _KANA_RE.search(title):
        return True
    return False


def detect_file_type(title: str, torznab_cats: Optional[List[str]] = None) -> Dict[str, str]:
    """根据 Torznab 分类 ID 与标题特征推断资源主文件类型。"""
    cat_ints: List[int] = []
    for raw_cat in torznab_cats or []:
        try:
            cat_ints.append(int(raw_cat))
        except Exception:
            pass

    if 7030 in cat_ints or _COMIC_TITLE_RE.search(title or ""):
        code = "comic"
    elif _EBOOK_TITLE_RE.search(title or "") or any(c in (7000, 7010, 7020, 7040, 7050) for c in cat_ints):
        code = "ebook"
    elif _AUDIO_TITLE_RE.search(title or "") or any(3000 <= c < 4000 for c in cat_ints):
        code = "audio"
    elif _GAME_TITLE_RE.search(title or "") or 4050 in cat_ints or any(1000 <= c < 2000 for c in cat_ints):
        code = "game"
    elif _SOFTWARE_TITLE_RE.search(title or "") or any(4000 <= c < 4050 for c in cat_ints):
        code = "software"
    elif _VIDEO_TITLE_RE.search(title or "") or any(2000 <= c < 3000 or 5000 <= c < 6000 for c in cat_ints):
        code = "video"
    elif _ARCHIVE_TITLE_RE.search(title or ""):
        code = "archive"
    else:
        code = "other"

    return {"code": code, "label": FILE_TYPE_LABELS_ZH[code]}


def format_bytes(num: Any) -> str:
    """将字节数格式化为易读字符串。"""
    try:
        val = float(num or 0)
    except Exception:
        return "0 B"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if val < 1024 or unit == "TB":
            return f"{val:.2f} {unit}" if unit != "B" else f"{int(val)} B"
        val /= 1024.0
    return f"{val:.2f} TB"


# Python 3.8+ Optional 兜底导入
from typing import Optional  # noqa: E402
