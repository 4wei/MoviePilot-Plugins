# -*- coding: utf-8 -*-
"""
通用下载器抽象与安全校验模块（qBittorrent + Transmission）。

仅依赖 Python 标准库，支持从 MoviePilot 下载器配置中选择多个实例，
并提供路径防穿越校验与严格标签隔离的自动移种留文件能力。
"""

import base64
import http.cookiejar
import json
import os
import posixpath
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

try:
    from .classifier import format_bytes
except ImportError:
    from classifier import format_bytes


def _to_int(val: Any, default: int = 0) -> int:
    """安全转换为整数。"""
    try:
        return int(float(val))
    except Exception:
        return default


def _build_direct_opener(use_cookie_jar: bool = False) -> urllib.request.OpenerDirector:
    """构建绕过系统 HTTP 代理的内网直连 opener。"""
    handlers: List[Any] = [urllib.request.ProxyHandler({})]
    if use_cookie_jar:
        handlers.append(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    return urllib.request.build_opener(*handlers)


MAX_DL_RESPONSE_BYTES = 5 * 1024 * 1024
_SAFE_HASH_RE = re.compile(r"^[0-9a-zA-Z]{16,64}$")


def validate_download_url(url: str) -> str:
    """校验下载链接协议，仅允许 magnet:、http:// 或 https://。"""
    candidate = str(url or "").strip()
    if not candidate:
        raise ValueError("缺少磁力或种子地址")
    if any(ch in candidate for ch in ("\x00", "\r", "\n", "\t")):
        raise ValueError("下载链接包含非法控制字符")
    lower = candidate.lower()
    if lower.startswith("magnet:?"):
        return candidate
    if lower.startswith("http://") or lower.startswith("https://"):
        parsed = urllib.parse.urlparse(candidate)
        if not parsed.hostname:
            raise ValueError("下载链接缺少有效主机名")
        return candidate
    raise ValueError("仅支持 magnet:、http:// 或 https:// 下载链接")


def validate_hashes(hashes: List[str], max_items: int = 50) -> List[str]:
    """校验任务 Hash 列表，防止参数注入与批量误操作。"""
    cleaned: List[str] = []
    for raw in hashes or []:
        h = str(raw or "").strip()
        if not h:
            continue
        if not _SAFE_HASH_RE.match(h):
            raise ValueError("包含非法的任务 Hash")
        if h not in cleaned:
            cleaned.append(h)
    if not cleaned:
        raise ValueError("缺少有效任务 Hash")
    if len(cleaned) > max_items:
        raise ValueError(f"单次最多操作 {max_items} 个任务")
    return cleaned


def _read_capped(resp, limit: int = MAX_DL_RESPONSE_BYTES) -> bytes:
    """限制下载器响应大小，防止内存耗尽。"""
    data = resp.read(limit + 1)
    if len(data) > limit:
        raise ValueError("下载器响应体超出安全大小上限")
    return data


def sanitize_save_path(raw_path: str, fallback: str = "/downloads/direct") -> str:
    """校验并规范化保存路径，拒绝目录穿越（..）、空字节及控制字符。"""
    candidate = str(raw_path or "").strip() or str(fallback or "/downloads/direct").strip()
    if any(ch in candidate for ch in ("\x00", "\r", "\n", "\t")):
        raise ValueError("保存路径包含非法控制字符")
    if "\\" in candidate:
        candidate = candidate.replace("\\", "/")
    parts = [p for p in candidate.split("/") if p]
    if ".." in parts:
        raise ValueError("保存路径不允许包含上级目录跳转 (..)")
    normalized = posixpath.normpath(candidate)
    if not normalized.startswith("/"):
        raise ValueError("保存路径必须为绝对路径（以 / 开头）")
    return normalized


def normalize_base_url(host: str, port: int, default_port: int) -> str:
    """将下载器 host 与 port 规范化为完整 HTTP(S) 基地址。"""
    base = str(host or "127.0.0.1").strip().rstrip("/")
    if not base.startswith("http://") and not base.startswith("https://"):
        base = f"http://{base}"
    parsed = urllib.parse.urlparse(base)
    if parsed.port is None:
        use_port = int(port or default_port)
        return f"{parsed.scheme}://{parsed.hostname}:{use_port}"
    return base


class QBittorrentClient:
    """qBittorrent WebUI API v2 轻量客户端。"""

    client_type = "qbittorrent"
    supports_tags = True

    def __init__(self, host: str, port: int, username: str, password: str, timeout: int = 12) -> None:
        """初始化 qBittorrent 连接参数。"""
        self._base_url = normalize_base_url(host, port, 8080)
        self._username = username or ""
        self._password = password or ""
        self._timeout = timeout
        self._opener = _build_direct_opener(use_cookie_jar=True)
        self._logged_in = False

    def _login(self) -> None:
        """登录 qBittorrent WebUI 获取会话 Cookie。"""
        if self._logged_in:
            return
        data = urllib.parse.urlencode(
            {"username": self._username, "password": self._password}
        ).encode("utf-8")
        req = urllib.request.Request(
            f"{self._base_url}/api/v2/auth/login",
            data=data,
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": self._base_url,
            },
            method="POST",
        )
        with self._opener.open(req, timeout=self._timeout) as resp:
            body = _read_capped(resp).decode("utf-8", errors="replace").strip()
            if resp.status >= 400 or body.lower() == "fails":
                raise RuntimeError(f"qBittorrent 登录失败: {body or resp.status}")
        self._logged_in = True

    def _request(self, path: str, data: Optional[dict] = None, method: str = "GET", retry: bool = True) -> bytes:
        """发起带自动登录与 403 重试的 qB API 请求。"""
        self._login()
        url = f"{self._base_url}{path}"
        body_bytes = None
        headers = {"Referer": self._base_url}
        if data is not None:
            body_bytes = urllib.parse.urlencode(data, doseq=True).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = urllib.request.Request(url, data=body_bytes, headers=headers, method=method)
        try:
            with self._opener.open(req, timeout=self._timeout) as resp:
                return _read_capped(resp)
        except urllib.error.HTTPError as exc:
            if exc.code == 403 and retry:
                self._logged_in = False
                return self._request(path, data=data, method=method, retry=False)
            raise

    def get_version(self) -> str:
        """获取 qBittorrent 应用版本号。"""
        return self._request("/api/v2/app/version", method="GET").decode("utf-8", errors="replace").strip()

    def list_torrents(self, tag: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取全部或指定标签的任务列表。"""
        query = f"?tag={urllib.parse.quote(tag)}" if tag and tag.upper() != "ALL" else ""
        raw = self._request(f"/api/v2/torrents/info{query}", method="GET")
        return json.loads(raw.decode("utf-8", errors="replace"))

    def get_files(self, torrent_hash: str) -> List[Dict[str, Any]]:
        """获取指定任务内部的文件列表。"""
        raw = self._request(
            f"/api/v2/torrents/files?hash={urllib.parse.quote(torrent_hash)}",
            method="GET",
        )
        return json.loads(raw.decode("utf-8", errors="replace"))

    def add_torrent(
        self,
        url: str,
        save_path: str,
        tag: str = "DIRECT",
        seeding_time_limit: int = 0,
        paused: bool = False,
        sequential: bool = False,
    ) -> str:
        """向 qBittorrent 提交磁力或种子下载任务。"""
        safe_path = sanitize_save_path(save_path)
        payload = {
            "urls": url,
            "savepath": safe_path,
            "tags": tag or "",
            "paused": "true" if paused else "false",
            "autoTMM": "false",
            "sequentialDownload": "true" if sequential else "false",
            "seedingTimeLimit": str(int(seeding_time_limit)),
        }
        if int(seeding_time_limit) == 0:
            payload["ratioLimit"] = "0"
        raw = self._request("/api/v2/torrents/add", data=payload, method="POST")
        return raw.decode("utf-8", errors="replace").strip()

    def pause(self, hashes: List[str]) -> str:
        """暂停指定任务。"""
        raw = self._request("/api/v2/torrents/pause", data={"hashes": "|".join(hashes)}, method="POST")
        return raw.decode("utf-8", errors="replace").strip()

    def resume(self, hashes: List[str]) -> str:
        """恢复指定任务。"""
        raw = self._request("/api/v2/torrents/resume", data={"hashes": "|".join(hashes)}, method="POST")
        return raw.decode("utf-8", errors="replace").strip()

    def delete(self, hashes: List[str], delete_files: bool = False) -> str:
        """删除指定任务（默认保留磁盘文件）。"""
        raw = self._request(
            "/api/v2/torrents/delete",
            data={"hashes": "|".join(hashes), "deleteFiles": "true" if delete_files else "false"},
            method="POST",
        )
        return raw.decode("utf-8", errors="replace").strip()

    def reannounce(self, hashes: List[str]) -> str:
        """重新向 Tracker 汇报。"""
        raw = self._request("/api/v2/torrents/reannounce", data={"hashes": "|".join(hashes)}, method="POST")
        return raw.decode("utf-8", errors="replace").strip()

    def set_seeding_limit(self, hashes: List[str], seeding_time_limit: int) -> str:
        """设置指定任务的做种时间限制（分钟）。"""
        raw = self._request(
            "/api/v2/torrents/setShareLimits",
            data={
                "hashes": "|".join(hashes),
                "ratioLimit": "-2",
                "seedingTimeLimit": str(int(seeding_time_limit)),
            },
            method="POST",
        )
        return raw.decode("utf-8", errors="replace").strip()

    def transfer_info(self) -> Dict[str, Any]:
        """获取全局传输速率与连接状态。"""
        raw = self._request("/api/v2/transfer/info", method="GET")
        return json.loads(raw.decode("utf-8", errors="replace"))


class TransmissionClient:
    """Transmission RPC 客户端（支持 labels 标签与标准任务控制）。"""

    client_type = "transmission"
    supports_tags = True

    _STATUS_MAP = {
        0: "stoppedUP",
        1: "checkingUP",
        2: "checkingUP",
        3: "queuedDL",
        4: "downloading",
        5: "queuedUP",
        6: "uploading",
    }

    def __init__(self, host: str, port: int, username: str, password: str, timeout: int = 12) -> None:
        """初始化 Transmission RPC 连接参数。"""
        base = normalize_base_url(host, port, 9091)
        self._rpc_url = f"{base}/transmission/rpc"
        self._username = username or ""
        self._password = password or ""
        self._timeout = timeout
        self._session_id = ""
        self._opener = _build_direct_opener(use_cookie_jar=False)

    def _rpc(self, method: str, arguments: Optional[Dict[str, Any]] = None, retry: bool = True) -> Dict[str, Any]:
        """调用 Transmission JSON-RPC 接口并自动处理 409 Session-Id 握手。"""
        body = json.dumps({"method": method, "arguments": arguments or {}}).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self._session_id:
            headers["X-Transmission-Session-Id"] = self._session_id
        if self._username or self._password:
            creds = f"{self._username}:{self._password}".encode("utf-8")
            headers["Authorization"] = f"Basic {base64.b64encode(creds).decode('ascii')}"
        req = urllib.request.Request(self._rpc_url, data=body, headers=headers, method="POST")
        try:
            with self._opener.open(req, timeout=self._timeout) as resp:
                data = json.loads(_read_capped(resp).decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as exc:
            if exc.code == 409 and retry:
                self._session_id = exc.headers.get("X-Transmission-Session-Id", "")
                return self._rpc(method, arguments=arguments, retry=False)
            raise
        if data.get("result") != "success":
            raise RuntimeError(f"Transmission RPC 失败: {data.get('result')}")
        return data.get("arguments") or {}

    def get_version(self) -> str:
        """获取 Transmission 版本号。"""
        args = self._rpc("session-get")
        return str(args.get("version") or "unknown")

    def list_torrents(self, tag: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取任务列表并转换为与 qBittorrent 兼容的统一字段。"""
        args = self._rpc(
            "torrent-get",
            {
                "fields": [
                    "id",
                    "hashString",
                    "name",
                    "status",
                    "percentDone",
                    "totalSize",
                    "leftUntilDone",
                    "rateDownload",
                    "rateUpload",
                    "eta",
                    "uploadRatio",
                    "secondsSeeding",
                    "seedIdleLimit",
                    "labels",
                    "downloadDir",
                    "peersSendingToUs",
                    "peersGettingFromUs",
                    "addedDate",
                ]
            },
        )
        items: List[Dict[str, Any]] = []
        filter_tag = str(tag or "").strip()
        for t in args.get("torrents") or []:
            labels = [str(x).strip() for x in (t.get("labels") or []) if str(x).strip()]
            if filter_tag and filter_tag.upper() != "ALL" and filter_tag not in labels:
                continue
            status_code = _to_int(t.get("status"), 0)
            pct = float(t.get("percentDone") or 0)
            state = self._STATUS_MAP.get(status_code, "unknown")
            if status_code == 0 and pct < 0.9999:
                state = "pausedDL"
            items.append(
                {
                    "hash": str(t.get("hashString") or ""),
                    "name": str(t.get("name") or ""),
                    "state": state,
                    "progress": pct,
                    "size": _to_int(t.get("totalSize"), 0),
                    "amount_left": _to_int(t.get("leftUntilDone"), 0),
                    "dlspeed": _to_int(t.get("rateDownload"), 0),
                    "upspeed": _to_int(t.get("rateUpload"), 0),
                    "eta": _to_int(t.get("eta"), 0),
                    "ratio": float(t.get("uploadRatio") or 0),
                    "seeding_time": _to_int(t.get("secondsSeeding"), 0),
                    "seeding_time_limit": _to_int(t.get("seedIdleLimit"), -2),
                    "tags": ", ".join(labels),
                    "save_path": str(t.get("downloadDir") or ""),
                    "content_path": str(t.get("downloadDir") or ""),
                    "num_seeds": _to_int(t.get("peersSendingToUs"), 0),
                    "num_leechs": _to_int(t.get("peersGettingFromUs"), 0),
                    "added_on": _to_int(t.get("addedDate"), 0),
                }
            )
        return items

    def get_files(self, torrent_hash: str) -> List[Dict[str, Any]]:
        """获取指定任务内部的文件列表。"""
        args = self._rpc("torrent-get", {"ids": [torrent_hash], "fields": ["files", "fileStats"]})
        torrents = args.get("torrents") or []
        if not torrents:
            return []
        files = torrents[0].get("files") or []
        stats = torrents[0].get("fileStats") or []
        items: List[Dict[str, Any]] = []
        for idx, fobj in enumerate(files):
            length = _to_int(fobj.get("length"), 0)
            done = _to_int(fobj.get("bytesCompleted"), 0)
            prog = (done / length) if length > 0 else 1.0
            prio = _to_int(stats[idx].get("priority"), 0) if idx < len(stats) else 0
            items.append(
                {
                    "index": idx,
                    "name": str(fobj.get("name") or ""),
                    "size": length,
                    "progress": prog,
                    "priority": prio,
                }
            )
        return items

    def add_torrent(
        self,
        url: str,
        save_path: str,
        tag: str = "DIRECT",
        seeding_time_limit: int = 0,
        paused: bool = False,
        sequential: bool = False,
    ) -> str:
        """向 Transmission 提交磁力或种子下载任务。"""
        safe_path = sanitize_save_path(save_path)
        arguments: Dict[str, Any] = {
            "filename": url,
            "download-dir": safe_path,
            "paused": bool(paused),
        }
        if tag:
            arguments["labels"] = [tag]
        res = self._rpc("torrent-add", arguments)
        added = res.get("torrent-added") or res.get("torrent-duplicate") or {}
        if added.get("hashString") and int(seeding_time_limit) == 0:
            self._rpc(
                "torrent-set",
                {"ids": [added["hashString"]], "seedRatioMode": 1, "seedRatioLimit": 0},
            )
        return "Ok."

    def pause(self, hashes: List[str]) -> str:
        """暂停指定任务。"""
        self._rpc("torrent-stop", {"ids": hashes})
        return "Ok."

    def resume(self, hashes: List[str]) -> str:
        """恢复指定任务。"""
        self._rpc("torrent-start", {"ids": hashes})
        return "Ok."

    def delete(self, hashes: List[str], delete_files: bool = False) -> str:
        """删除指定任务（默认保留磁盘文件）。"""
        self._rpc("torrent-remove", {"ids": hashes, "delete-local-data": bool(delete_files)})
        return "Ok."

    def reannounce(self, hashes: List[str]) -> str:
        """重新向 Tracker 汇报。"""
        self._rpc("torrent-reannounce", {"ids": hashes})
        return "Ok."

    def set_seeding_limit(self, hashes: List[str], seeding_time_limit: int) -> str:
        """设置指定任务的做种时间限制（分钟）。"""
        if int(seeding_time_limit) == 0:
            self._rpc("torrent-set", {"ids": hashes, "seedRatioMode": 1, "seedRatioLimit": 0})
        elif int(seeding_time_limit) < 0:
            self._rpc("torrent-set", {"ids": hashes, "seedRatioMode": 2, "seedIdleMode": 2})
        else:
            self._rpc("torrent-set", {"ids": hashes, "seedIdleMode": 1, "seedIdleLimit": int(seeding_time_limit)})
        return "Ok."

    def transfer_info(self) -> Dict[str, Any]:
        """获取全局传输速率与状态。"""
        stats = self._rpc("session-stats")
        return {
            "dl_info_speed": _to_int(stats.get("downloadSpeed"), 0),
            "up_info_speed": _to_int(stats.get("uploadSpeed"), 0),
            "connection_status": "connected",
        }


def create_downloader_client(entry: Dict[str, Any], timeout: int = 12):
    """根据 MoviePilot 下载器配置条目创建对应客户端实例。"""
    dtype = str(entry.get("type") or "").strip().lower()
    cfg = entry.get("config") or {}
    host = str(cfg.get("host") or "127.0.0.1")
    username = str(cfg.get("username") or "")
    password = str(cfg.get("password") or "")
    if dtype == "transmission":
        return TransmissionClient(
            host=host,
            port=_to_int(cfg.get("port") or 9091, 9091),
            username=username,
            password=password,
            timeout=timeout,
        )
    if dtype == "qbittorrent":
        return QBittorrentClient(
            host=host,
            port=_to_int(cfg.get("port") or 8080, 8080),
            username=username,
            password=password,
            timeout=timeout,
        )
    raise ValueError(f"不支持的下载器类型: {dtype}")


def select_completed_removable_hashes(
    raw_tasks: List[Dict[str, Any]],
    target_tag: str,
    exclude_tags: Optional[List[str]] = None,
) -> List[str]:
    """筛选出可安全自动移种留文件的已完成任务 Hash 列表。

    安全规则：
    1. 必须包含 target_tag；
    2. 绝不包含 exclude_tags（默认含 MOVIEPILOT）；
    3. 尊重用户显式设置的不限做种（seeding_time_limit == -1）；
    4. 必须 progress >= 0.9999、amount_left == 0 且处于完成/做种态。
    """
    excluded = {str(x).strip() for x in (exclude_tags or ["MOVIEPILOT"]) if str(x).strip()}
    completed_states = {"uploading", "stalledUP", "pausedUP", "stoppedUP", "queuedUP", "forcedUP"}
    result: List[str] = []
    for task in raw_tasks or []:
        tags = [x.strip() for x in str(task.get("tags") or "").split(",") if x.strip()]
        if not target_tag or target_tag not in tags:
            continue
        if any(ex in tags for ex in excluded):
            continue
        if _to_int(task.get("seeding_time_limit"), 0) == -1:
            continue
        progress = float(task.get("progress") or 0)
        amount_left = _to_int(task.get("amount_left"), 1)
        state = str(task.get("state") or "")
        thash = str(task.get("hash") or "").strip()
        if thash and progress >= 0.9999 and amount_left == 0 and state in completed_states:
            result.append(thash)
    return result


def normalize_task_row(task: Dict[str, Any]) -> Dict[str, Any]:
    """将下载器任务记录标准化为前端展示字段。"""
    size = _to_int(task.get("size"), 0)
    dlspeed = _to_int(task.get("dlspeed"), 0)
    upspeed = _to_int(task.get("upspeed"), 0)
    return {
        "hash": task.get("hash", ""),
        "name": task.get("name", ""),
        "state": task.get("state", ""),
        "progress": round(float(task.get("progress") or 0) * 100, 1),
        "size": size,
        "size_text": format_bytes(size),
        "dlspeed": dlspeed,
        "dlspeed_text": f"{format_bytes(dlspeed)}/s",
        "upspeed": upspeed,
        "upspeed_text": f"{format_bytes(upspeed)}/s",
        "eta": _to_int(task.get("eta"), 0),
        "ratio": round(float(task.get("ratio") or 0), 2),
        "seeding_time": _to_int(task.get("seeding_time"), 0),
        "seeding_time_limit": _to_int(task.get("seeding_time_limit"), -2),
        "tags": task.get("tags", ""),
        "save_path": task.get("save_path", ""),
        "content_path": task.get("content_path", ""),
        "num_seeds": _to_int(task.get("num_seeds"), 0),
        "num_leechs": _to_int(task.get("num_leechs"), 0),
        "added_on": _to_int(task.get("added_on"), 0),
    }
