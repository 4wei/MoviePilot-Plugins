# -*- coding: utf-8 -*-
"""
中立索引源适配器模块（Jackett Torznab + Prowlarr v1 REST API）。

本模块不内置任何站点源、不附带任何索引器列表或规则，仅查询用户自己在
Jackett 或 Prowlarr 中已配置并启用的索引器。
"""

import concurrent.futures
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Any, Dict, List, Optional, Tuple

try:
    from .classifier import detect_chinese, detect_file_type, format_bytes
except ImportError:
    from classifier import detect_chinese, detect_file_type, format_bytes

TORZNAB_NS = "http://torznab.com/schemas/2015/feed"
MAGNET_BTIH_RE = re.compile(r"btih:([0-9a-fA-F]{40}|[a-zA-Z2-7]{32})", re.IGNORECASE)
MAX_RESPONSE_BYTES = 5 * 1024 * 1024
_APIKEY_QUERY_RE = re.compile(r"(apikey|api_key|token|password)=[^&\s\"']+", re.IGNORECASE)
_APIKEY_HEADER_RE = re.compile(r"(x-api-key\s*[:=]\s*)[^\s\"',]+", re.IGNORECASE)
_XML_UNSAFE_RE = re.compile(r"<!\s*(DOCTYPE|ENTITY)\b", re.IGNORECASE)


def validate_http_url(url: str) -> str:
    """校验 HTTP(S) 服务地址，阻止 file:// 等非预期协议与控制字符。"""
    candidate = str(url or "").strip().rstrip("/")
    if not candidate:
        return ""
    if any(ch in candidate for ch in ("\x00", "\r", "\n", "\t", " ")):
        raise ValueError("服务地址包含非法空白或控制字符")
    parsed = urllib.parse.urlparse(candidate)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("服务地址仅支持 http:// 或 https:// 协议")
    if not parsed.hostname:
        raise ValueError("服务地址缺少有效主机名")
    return candidate


def redact_secrets(text: Any) -> str:
    """脱敏异常信息中的 API Key、Token 与密码参数。"""
    raw = str(text or "")
    raw = _APIKEY_QUERY_RE.sub(r"\1=***", raw)
    raw = _APIKEY_HEADER_RE.sub(r"\1***", raw)
    return raw[:160]


def _read_capped(resp, limit: int = MAX_RESPONSE_BYTES) -> bytes:
    """限制单次 HTTP 响应读取大小，防止超大响应导致内存耗尽。"""
    data = resp.read(limit + 1)
    if len(data) > limit:
        raise ValueError("响应体超出安全大小上限")
    return data


def _safe_http_link(raw_url: str) -> str:
    """仅保留 http:// 或 https:// 链接，防止 javascript: 等 XSS 链接注入。"""
    candidate = str(raw_url or "").strip()
    if candidate.startswith("http://") or candidate.startswith("https://"):
        return candidate
    return ""

# 标准 Torznab 分类映射（all 表示不限制分类）
CATEGORY_MAP: Dict[str, str] = {
    "all": "",
    "software": "4000,4010,4020,4030,4040",
    "games": "4050,1000,1010,1020,1030,1040,1050,1080",
    "books": "7000,7010,7020,7030,7040,7050",
    "audio": "3000,3010,3020,3030,3040",
    "movies": "2000",
    "tv": "5000",
    "anime": "5070",
}


def to_int(val: Any, default: int = 0) -> int:
    """安全转换为整数。"""
    try:
        return int(float(val))
    except Exception:
        return default


def extract_infohash(link: str, magnet: str = "") -> str:
    """从磁力链接或 URL 中提取标准小写 infohash。"""
    for text in (magnet, link):
        if not text:
            continue
        match = MAGNET_BTIH_RE.search(text)
        if match:
            return match.group(1).lower()
    return ""


def parse_pubdate(raw: str) -> Tuple[str, float]:
    """解析 RSS/ISO 发布时间为显示字符串与 Unix 时间戳。"""
    if not raw:
        return "", 0.0
    try:
        dt = parsedate_to_datetime(raw)
        return dt.strftime("%Y-%m-%d %H:%M"), dt.timestamp()
    except Exception:
        pass
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M"), dt.timestamp()
    except Exception:
        return raw[:19], 0.0


def build_direct_opener() -> urllib.request.OpenerDirector:
    """构建绕过系统 HTTP 代理的内网直连 opener。"""
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def parse_torznab_xml(xml_text: str, indexer_id: str, indexer_name: str) -> List[Dict[str, Any]]:
    """解析 Torznab XML 响应为统一的资源条目列表（拦截 DOCTYPE/ENTITY 防 XXE）。"""
    if _XML_UNSAFE_RE.search(xml_text or ""):
        raise ValueError("检测到不安全的 XML 声明（已拦截）")
    root = ET.fromstring(xml_text)
    rows: List[Dict[str, Any]] = []
    for item in root.findall(".//item"):
        title = (item.findtext("title") or "").strip()
        if not title:
            continue
        enclosure = item.find("enclosure")
        enc_url = enclosure.attrib.get("url", "") if enclosure is not None else ""
        link = (item.findtext("link") or "").strip() or enc_url
        details = _safe_http_link(item.findtext("comments") or item.findtext("guid") or "")
        size_bytes = to_int(
            item.findtext("size") or (enclosure.attrib.get("length") if enclosure is not None else 0)
        )
        pub_str, pub_ts = parse_pubdate((item.findtext("pubDate") or "").strip())

        attrs: Dict[str, str] = {}
        torznab_cats: List[str] = []
        for attr in item.findall(f"{{{TORZNAB_NS}}}attr"):
            name = attr.attrib.get("name", "")
            val = attr.attrib.get("value", "")
            if name == "category" and val:
                torznab_cats.append(val)
            elif name:
                attrs[name] = val

        magnet = attrs.get("magneturl", "")
        if not magnet and link.startswith("magnet:"):
            magnet = link
        download_url = magnet or enc_url or link
        if not download_url:
            continue
        infohash = (attrs.get("infohash") or extract_infohash(download_url, magnet)).lower()
        seeders = to_int(attrs.get("seeders"), 0)
        peers = to_int(attrs.get("peers"), 0)
        leechers = max(0, peers - seeders) if peers >= seeders else 0
        if size_bytes <= 0:
            size_bytes = to_int(attrs.get("size"), 0)

        ftype = detect_file_type(title, torznab_cats)
        rows.append(
            {
                "title": title,
                "indexer_id": indexer_id,
                "site": indexer_name,
                "sites": [indexer_name],
                "download_url": download_url,
                "magnet": magnet,
                "is_magnet": download_url.startswith("magnet:"),
                "details_url": details,
                "infohash": infohash,
                "size": size_bytes,
                "size_text": format_bytes(size_bytes),
                "seeders": seeders,
                "leechers": leechers,
                "peers": peers,
                "pubdate": pub_str,
                "pubdate_ts": pub_ts,
                "is_chinese": detect_chinese(title),
                "file_type": ftype["code"],
                "file_type_label": ftype["label"],
                "torznab_cats": torznab_cats,
            }
        )
    return rows


def parse_prowlarr_results(items: List[Dict[str, Any]], name_map: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
    """解析 Prowlarr v1 /api/v1/search JSON 响应为统一资源条目列表。"""
    rows: List[Dict[str, Any]] = []
    name_map = name_map or {}
    for item in items or []:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()
        if not title:
            continue
        raw_iid = str(item.get("indexerId") if item.get("indexerId") is not None else item.get("indexer") or "").strip()
        indexer_name = str(item.get("indexer") or name_map.get(raw_iid) or raw_iid).strip()
        magnet = str(item.get("magnetUrl") or "").strip()
        download_url = str(item.get("downloadUrl") or "").strip() or magnet
        if not magnet and download_url.startswith("magnet:"):
            magnet = download_url
        if not download_url:
            continue
        details = _safe_http_link(item.get("infoUrl") or item.get("guid") or "")
        size_bytes = to_int(item.get("size"), 0)
        seeders = to_int(item.get("seeders"), 0)
        leechers = to_int(item.get("leechers"), 0)
        peers = seeders + leechers
        pub_str, pub_ts = parse_pubdate(str(item.get("publishDate") or "").strip())
        raw_cats = item.get("categories") or []
        torznab_cats: List[str] = []
        for cat in raw_cats:
            if isinstance(cat, dict) and cat.get("id") is not None:
                torznab_cats.append(str(cat["id"]))
            elif cat is not None:
                torznab_cats.append(str(cat))
        infohash = str(item.get("infoHash") or extract_infohash(download_url, magnet)).lower()
        ftype = detect_file_type(title, torznab_cats)
        rows.append(
            {
                "title": title,
                "indexer_id": raw_iid or indexer_name.lower(),
                "site": indexer_name,
                "sites": [indexer_name],
                "download_url": download_url,
                "magnet": magnet,
                "is_magnet": download_url.startswith("magnet:"),
                "details_url": details,
                "infohash": infohash,
                "size": size_bytes,
                "size_text": format_bytes(size_bytes),
                "seeders": seeders,
                "leechers": leechers,
                "peers": peers,
                "pubdate": pub_str,
                "pubdate_ts": pub_ts,
                "is_chinese": detect_chinese(title),
                "file_type": ftype["code"],
                "file_type_label": ftype["label"],
                "torznab_cats": torznab_cats,
            }
        )
    return rows


class JackettBackend:
    """Jackett Torznab 适配器。"""

    backend_type = "jackett"

    def __init__(self, host: str, api_key: str, timeout: int = 18) -> None:
        """初始化 Jackett 连接参数。"""
        self.host = str(host or "").strip().rstrip("/")
        self.api_key = str(api_key or "").strip()
        self.timeout = max(5, min(60, int(timeout or 18)))

    def list_indexers(self, timeout: int = 8) -> List[Dict[str, str]]:
        """获取用户在 Jackett 中已配置并启用的索引器列表。"""
        if not self.host or not self.api_key:
            return []
        url = (
            f"{self.host}/api/v2.0/indexers/all/results/torznab/api"
            f"?apikey={urllib.parse.quote(self.api_key)}&t=indexers&configured=true"
        )
        opener = build_direct_opener()
        with opener.open(url, timeout=timeout) as resp:
            xml_text = _read_capped(resp).decode("utf-8", errors="replace")
        if _XML_UNSAFE_RE.search(xml_text):
            raise ValueError("检测到不安全的 XML 声明（已拦截）")
        root = ET.fromstring(xml_text)
        result: List[Dict[str, str]] = []
        for idx in root.findall(".//indexer"):
            iid = idx.attrib.get("id", "").strip()
            title_el = idx.find("title")
            name = title_el.text.strip() if title_el is not None and title_el.text else iid
            if iid:
                result.append({"id": iid, "name": name})
        result.sort(key=lambda x: x["name"].lower())
        return result

    def query_indexer(
        self,
        indexer_id: str,
        indexer_name: str,
        keyword: str,
        category: str = "all",
        limit: int = 50,
        timeout: Optional[int] = None,
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """查询单个 Jackett 索引器并返回结果与耗时统计。"""
        params: Dict[str, Any] = {
            "apikey": self.api_key,
            "t": "search",
            "q": keyword,
            "limit": limit,
        }
        cat_val = CATEGORY_MAP.get(category, "")
        if cat_val:
            params["cat"] = cat_val
        url = (
            f"{self.host}/api/v2.0/indexers/{urllib.parse.quote(indexer_id)}"
            f"/results/torznab/api?{urllib.parse.urlencode(params)}"
        )
        opener = build_direct_opener()
        t0 = time.monotonic()
        try:
            with opener.open(url, timeout=timeout or self.timeout) as resp:
                xml_text = _read_capped(resp).decode("utf-8", errors="replace")
            elapsed_ms = int((time.monotonic() - t0) * 1000)
            rows = parse_torznab_xml(xml_text, indexer_id, indexer_name)
            return rows, {
                "id": indexer_id,
                "name": indexer_name,
                "ok": True,
                "count": len(rows),
                "ms": elapsed_ms,
                "error": "",
            }
        except Exception as exc:
            elapsed_ms = int((time.monotonic() - t0) * 1000)
            return [], {
                "id": indexer_id,
                "name": indexer_name,
                "ok": False,
                "count": 0,
                "ms": elapsed_ms,
                "error": redact_secrets(exc)[:100],
            }


class ProwlarrBackend:
    """Prowlarr v1 REST API 适配器。"""

    backend_type = "prowlarr"

    def __init__(self, host: str, api_key: str, timeout: int = 18) -> None:
        """初始化 Prowlarr 连接参数。"""
        self.host = str(host or "").strip().rstrip("/")
        self.api_key = str(api_key or "").strip()
        self.timeout = max(5, min(60, int(timeout or 18)))

    def _get_json(self, path: str, timeout: Optional[int] = None) -> Any:
        """发起带 X-Api-Key 认证的 GET 请求。"""
        url = f"{self.host}{path}"
        req = urllib.request.Request(url, headers={"X-Api-Key": self.api_key}, method="GET")
        opener = build_direct_opener()
        with opener.open(req, timeout=timeout or self.timeout) as resp:
            return json.loads(_read_capped(resp).decode("utf-8", errors="replace"))

    def list_indexers(self, timeout: int = 8) -> List[Dict[str, str]]:
        """获取用户在 Prowlarr 中已启用的索引器列表。"""
        if not self.host or not self.api_key:
            return []
        raw = self._get_json("/api/v1/indexer", timeout=timeout)
        result: List[Dict[str, str]] = []
        for idx in raw or []:
            if not isinstance(idx, dict):
                continue
            if not idx.get("enable", True):
                continue
            iid = str(idx.get("id") or "").strip()
            name = str(idx.get("name") or iid).strip()
            if iid:
                result.append({"id": iid, "name": name})
        result.sort(key=lambda x: x["name"].lower())
        return result

    def query_indexer(
        self,
        indexer_id: str,
        indexer_name: str,
        keyword: str,
        category: str = "all",
        limit: int = 50,
        timeout: Optional[int] = None,
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """查询单个 Prowlarr 索引器并返回结果与耗时统计。"""
        params: List[Tuple[str, str]] = [
            ("query", keyword),
            ("type", "search"),
            ("indexerIds", str(indexer_id)),
            ("limit", str(limit)),
        ]
        cat_val = CATEGORY_MAP.get(category, "")
        if cat_val:
            for c in cat_val.split(","):
                if c.strip():
                    params.append(("categories", c.strip()))
        query_str = urllib.parse.urlencode(params)
        t0 = time.monotonic()
        try:
            raw = self._get_json(f"/api/v1/search?{query_str}", timeout=timeout or self.timeout)
            elapsed_ms = int((time.monotonic() - t0) * 1000)
            rows = parse_prowlarr_results(raw, {str(indexer_id): indexer_name})
            return rows, {
                "id": str(indexer_id),
                "name": indexer_name,
                "ok": True,
                "count": len(rows),
                "ms": elapsed_ms,
                "error": "",
            }
        except Exception as exc:
            elapsed_ms = int((time.monotonic() - t0) * 1000)
            return [], {
                "id": str(indexer_id),
                "name": indexer_name,
                "ok": False,
                "count": 0,
                "ms": elapsed_ms,
                "error": redact_secrets(exc)[:100],
            }


def create_indexer_backend(backend_type: str, host: str, api_key: str, timeout: int = 18):
    """根据配置类型创建对应的索引源适配器。"""
    btype = str(backend_type or "jackett").strip().lower()
    if btype == "prowlarr":
        return ProwlarrBackend(host=host, api_key=api_key, timeout=timeout)
    return JackettBackend(host=host, api_key=api_key, timeout=timeout)


def benchmark_indexers(
    backend,
    catalog: List[Dict[str, str]],
    probe_keyword: str = "ubuntu",
    timeout: int = 10,
    max_workers: int = 8,
) -> List[Dict[str, Any]]:
    """使用合法公开测试词并发检测所有已配置索引器的连通性与响应耗时。"""
    if not catalog:
        return []
    stats: List[Dict[str, Any]] = []
    workers = max(1, min(max_workers, len(catalog)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {
            pool.submit(
                backend.query_indexer,
                item["id"],
                item["name"],
                probe_keyword,
                "all",
                5,
                timeout,
            ): item
            for item in catalog
        }
        try:
            for fut in concurrent.futures.as_completed(futs, timeout=timeout + 8):
                _, st = fut.result()
                stats.append(st)
        except concurrent.futures.TimeoutError:
            for fut, item in futs.items():
                if not fut.done():
                    fut.cancel()
                    stats.append(
                        {
                            "id": item["id"],
                            "name": item["name"],
                            "ok": False,
                            "count": 0,
                            "ms": timeout * 1000,
                            "error": "测速超时",
                        }
                    )
    stats.sort(key=lambda x: (not x["ok"], x["ms"], -x["count"]))
    return stats
