# -*- coding: utf-8 -*-
"""
DirectResourceSearch - MoviePilot V3 通用资源直搜与下载器管理插件。

核心特性：
1. 在左侧菜单注册独立全页入口（get_sidebar_nav + Vue 3 Module Federation），支持中英双语界面。
2. 中立对接用户自行配置的 Jackett（Torznab）或 Prowlarr（v1 REST API），不内置任何站点源或规则。
3. 支持多实例 qBittorrent / Transmission 下载器切换、自定义默认保存路径与预设目录列表，
   完全隔离 MoviePilot 影视自动整理/字幕/清理链路。
4. 内置严格标签隔离的「完成后自动移种留文件」规则（强制 delete_files=False）。
5. 内置可选的 X25519 + HKDF-SHA256 + ChaCha20-Poly1305 应用层端到端加密（纯 HTTP 内网可用）。
6. 内置环境自检、索引器一键测速、Workflow 动作与 Agent/MCP 工具注册。
"""

import concurrent.futures
import json
import os
import re
import socket
import time
import urllib.parse
from typing import Any, Dict, List, Optional, Tuple

from app.log import logger
from app.plugins import _PluginBase

try:
    from .classifier import format_bytes
    from .crypto import E2EEManager
    from .downloaders import (
        create_downloader_client,
        normalize_task_row,
        sanitize_save_path,
        select_completed_removable_hashes,
        validate_download_url,
        validate_hashes,
    )
    from .indexers import (
        benchmark_indexers,
        create_indexer_backend,
        redact_secrets,
        to_int,
        validate_http_url,
    )
    from .preflight import run_preflight
except ImportError:
    from classifier import format_bytes
    from crypto import E2EEManager
    from downloaders import (
        create_downloader_client,
        normalize_task_row,
        sanitize_save_path,
        select_completed_removable_hashes,
        validate_download_url,
        validate_hashes,
    )
    from indexers import (
        benchmark_indexers,
        create_indexer_backend,
        redact_secrets,
        to_int,
        validate_http_url,
    )
    from preflight import run_preflight

try:
    from app.db.systemconfig_oper import SystemConfigOper
except Exception:
    SystemConfigOper = None

try:
    from app.schemas.types import SystemConfigKey
except Exception:
    SystemConfigKey = None

try:
    from app.agent.tools.base import MoviePilotTool
except Exception:
    MoviePilotTool = None

try:
    from pydantic import BaseModel, Field
except Exception:
    BaseModel = None
    Field = None

try:
    from version import APP_VERSION
except Exception:
    APP_VERSION = ""

DEFAULT_SAVE_PATH = "/downloads/direct"
DEFAULT_BASE_ROOT = "/downloads"
DEFAULT_TAG = "DIRECT"
SECRET_MASK = "********"
_CRON_SIMPLE_RE = re.compile(r"^[\d*/,LWH#-]+(\s+[\d*/,LWH#-]+){4}$")


def _parse_str_list(raw: Any) -> List[str]:
    """将列表或逗号/换行分隔的字符串标准化为去空字符串列表。"""
    if isinstance(raw, list):
        return [str(x).strip() for x in raw if str(x).strip()]
    if isinstance(raw, str):
        parts = re.split(r"[\r\n,]+", raw)
        return [p.strip() for p in parts if p.strip()]
    return []


class DirectResourceSearch(_PluginBase):
    """通用资源直搜与下载器管理插件（V3 开源通用版）。"""

    plugin_name = "资源直搜"
    plugin_desc = "独立侧栏页面直接搜索用户自配的 Jackett/Prowlarr 索引器，直推 qBittorrent/Transmission 并与影视整理链完全隔离，支持应用层端到端加密与环境自检。"
    plugin_icon = "https://raw.githubusercontent.com/4wei/MoviePilot-Plugins/main/icons/DirectResourceSearch.png"
    plugin_version = "2.4.0"
    plugin_label = "站点"
    plugin_author = "4wei"
    author_url = "https://github.com/4wei"
    plugin_config_prefix = "directresourcesearch_"
    plugin_order = 15
    auth_level = 1

    _enabled: bool = False
    _indexer_backend: str = "jackett"
    _jackett_host: str = ""
    _jackett_api_key: str = ""
    _prowlarr_host: str = ""
    _prowlarr_api_key: str = ""
    _default_save_path: str = DEFAULT_SAVE_PATH
    _base_root: str = DEFAULT_BASE_ROOT
    _preset_save_paths: List[str] = []
    _downloader_name: str = ""
    _default_tag: str = DEFAULT_TAG
    _default_seeding_limit: int = 0
    _auto_remove_completed: bool = True
    _auto_remove_cron: str = "*/1 * * * *"
    _search_timeout: int = 18
    _search_budget: int = 25
    _result_limit: int = 50
    _default_indexers: List[str] = []
    _excluded_indexers: List[str] = []
    _enable_e2ee: bool = True
    _prefer_chinese_default: bool = True
    _default_sort: str = "seeders"
    _e2ee: E2EEManager = E2EEManager(enabled=False)
    _resolved_internal_host: Optional[str] = None

    def init_plugin(self, config: dict = None) -> None:
        """根据配置初始化插件状态并轮换端到端加密密钥对。"""
        self.stop_service()
        cfg = config or {}
        self._enabled = bool(cfg.get("enabled", False))
        backend = str(cfg.get("indexer_backend") or "jackett").strip().lower()
        self._indexer_backend = backend if backend in ("jackett", "prowlarr") else "jackett"
        self._jackett_host = str(cfg.get("jackett_host") or "").strip().rstrip("/")
        self._jackett_api_key = str(cfg.get("jackett_api_key") or "").strip()
        self._prowlarr_host = str(cfg.get("prowlarr_host") or "").strip().rstrip("/")
        self._prowlarr_api_key = str(cfg.get("prowlarr_api_key") or "").strip()

        raw_default_path = str(cfg.get("default_save_path") or DEFAULT_SAVE_PATH).strip() or DEFAULT_SAVE_PATH
        try:
            self._default_save_path = sanitize_save_path(raw_default_path, DEFAULT_SAVE_PATH)
        except ValueError:
            self._default_save_path = DEFAULT_SAVE_PATH

        raw_base_root = str(cfg.get("base_root") or DEFAULT_BASE_ROOT).strip().rstrip("/") or DEFAULT_BASE_ROOT
        try:
            self._base_root = sanitize_save_path(raw_base_root, DEFAULT_BASE_ROOT)
        except ValueError:
            self._base_root = DEFAULT_BASE_ROOT

        presets = _parse_str_list(cfg.get("preset_save_paths"))
        clean_presets: List[str] = []
        for p in presets:
            try:
                sp = sanitize_save_path(p)
                if sp not in clean_presets:
                    clean_presets.append(sp)
            except ValueError:
                continue
        if self._default_save_path not in clean_presets:
            clean_presets.insert(0, self._default_save_path)
        self._preset_save_paths = clean_presets

        self._downloader_name = str(cfg.get("downloader_name") or "").strip()
        self._default_tag = str(cfg.get("default_tag") or DEFAULT_TAG).strip() or DEFAULT_TAG
        self._default_seeding_limit = to_int(cfg.get("default_seeding_limit", 0), 0)
        self._auto_remove_completed = bool(cfg.get("auto_remove_completed", True))
        self._auto_remove_cron = str(cfg.get("auto_remove_cron") or "*/1 * * * *").strip() or "*/1 * * * *"
        self._search_timeout = max(5, min(60, to_int(cfg.get("search_timeout", 18), 18)))
        self._search_budget = max(8, min(90, to_int(cfg.get("search_budget", 25), 25)))
        self._result_limit = max(10, min(100, to_int(cfg.get("result_limit", 50), 50)))
        self._default_indexers = _parse_str_list(cfg.get("default_indexers"))
        self._excluded_indexers = _parse_str_list(cfg.get("excluded_indexers"))
        self._enable_e2ee = bool(cfg.get("enable_e2ee", True))
        self._prefer_chinese_default = bool(cfg.get("prefer_chinese_default", True))
        default_sort = str(cfg.get("default_sort") or "seeders").strip().lower()
        self._default_sort = default_sort if default_sort in ("seeders", "size", "pubdate") else "seeders"

        self._resolved_internal_host = None
        self._e2ee = E2EEManager(enabled=self._enable_e2ee)
        if self._enable_e2ee and not self._e2ee.available:
            logger.warn(f"【{self.plugin_name}】未检测到 cryptography 库，应用层加密不可用")

        logger.info(
            f"【{self.plugin_name}】v{self.plugin_version} 初始化完成：enabled={self._enabled}, "
            f"backend={self._indexer_backend}, e2ee={self._e2ee.active}, "
            f"key_id={self._e2ee.key_id or '-'}, tag={self._default_tag}, "
            f"seeding_limit={self._default_seeding_limit}"
        )

    def get_state(self) -> bool:
        """返回插件启用状态。"""
        return self._enabled

    @staticmethod
    def get_render_mode() -> Tuple[str, str]:
        """声明使用 Vue 3 模块联邦远程组件渲染。"""
        return "vue", "dist/assets"

    def get_sidebar_nav(self) -> List[Dict[str, Any]]:
        """在主界面左侧导航栏注册「资源搜索」全页入口。"""
        if not self.get_state():
            return []
        return [
            {
                "nav_key": "main",
                "title": "资源搜索",
                "icon": "mdi-magnify",
                "section": "discovery",
                "permission": "search",
                "order": 10,
            }
        ]

    @staticmethod
    def get_command() -> List[Dict[str, Any]]:
        """返回插件远程命令列表。"""
        return []

    def get_service(self) -> List[Dict[str, Any]]:
        """注册定时任务：定期检查并移出已完成且带本插件标签的任务（仅移种留文件）。"""
        if not self._enabled or not self._auto_remove_completed:
            return []
        try:
            from apscheduler.triggers.cron import CronTrigger

            return [
                {
                    "id": "DirectResourceSearchAutoRemove",
                    "name": "通用直下完成后自动移种留文件",
                    "trigger": CronTrigger.from_crontab(self._auto_remove_cron),
                    "func": self.cleanup_completed_direct_tasks,
                    "kwargs": {},
                }
            ]
        except Exception as exc:
            logger.warn(f"【{self.plugin_name}】注册自动移种定时任务失败：{exc}")
            return []

    def stop_service(self) -> None:
        """停止插件后台服务。"""
        return None

    def _current_config(self) -> Dict[str, Any]:
        """返回当前插件配置快照。"""
        return {
            "enabled": self._enabled,
            "indexer_backend": self._indexer_backend,
            "jackett_host": self._jackett_host,
            "jackett_api_key": self._jackett_api_key,
            "prowlarr_host": self._prowlarr_host,
            "prowlarr_api_key": self._prowlarr_api_key,
            "default_save_path": self._default_save_path,
            "base_root": self._base_root,
            "preset_save_paths": list(self._preset_save_paths),
            "downloader_name": self._downloader_name,
            "default_tag": self._default_tag,
            "default_seeding_limit": self._default_seeding_limit,
            "auto_remove_completed": self._auto_remove_completed,
            "auto_remove_cron": self._auto_remove_cron,
            "search_timeout": self._search_timeout,
            "search_budget": self._search_budget,
            "result_limit": self._result_limit,
            "default_indexers": list(self._default_indexers),
            "excluded_indexers": list(self._excluded_indexers),
            "enable_e2ee": self._enable_e2ee,
            "prefer_chinese_default": self._prefer_chinese_default,
            "default_sort": self._default_sort,
        }

    def get_form(self) -> Tuple[List[dict], Dict[str, Any]]:
        """Vue 模式下返回配置模型默认值。"""
        return [], self._current_config()

    def get_page(self) -> List[dict]:
        """Vue 模式下详情页由远程 Page 组件渲染。"""
        return []

    def get_dashboard_meta(self) -> Optional[List[Dict[str, str]]]:
        """注册首页仪表板组件（方便手机与桌面端第一屏快速直达）。"""
        if not self.get_state():
            return None
        return [{"key": "direct_search", "name": "资源直搜"}]

    def get_dashboard(self, key: str = "", **kwargs) -> Optional[Tuple[Dict[str, Any], Dict[str, Any], Optional[List[dict]]]]:
        """返回 Vue 仪表板组件布局与元数据配置。"""
        if not self.get_state():
            return None
        cols = {"cols": 12, "md": 6}
        attrs = {
            "refresh": 30,
            "border": True,
            "title": "资源直搜",
            "subtitle": "多源直搜与下载器状态",
        }
        return cols, attrs, None

    def get_api(self) -> List[Dict[str, Any]]:
        """注册供前端联邦组件与外部调用的 REST API。"""
        return [
            {
                "path": "/crypto/pubkey",
                "endpoint": self.api_crypto_pubkey,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "获取服务端临时 X25519 公钥（应用层端到端加密）",
            },
            {
                "path": "/status",
                "endpoint": self.api_status,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "获取插件状态、索引器清单、下载器列表与默认配置",
            },
            {
                "path": "/config",
                "endpoint": self.api_get_config,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "读取当前插件配置（API Key 脱敏）及可用下载器列表",
            },
            {
                "path": "/config",
                "endpoint": self.api_save_config,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "校验并保存插件配置（支持应用层端到端加密）",
            },
            {
                "path": "/preflight",
                "endpoint": self.api_preflight,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "执行运行环境自检（版本、加密库、索引源、下载器、路径）",
            },
            {
                "path": "/indexers/benchmark",
                "endpoint": self.api_benchmark_indexers,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "使用公开测试词并发检测已配置索引器的连通性与耗时",
            },
            {
                "path": "/search",
                "endpoint": self.api_search,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "并发搜索用户已配置的索引器（支持应用层端到端加密）",
            },
            {
                "path": "/dirs",
                "endpoint": self.api_dirs,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "列出预设保存目录及根目录下可选子目录",
            },
            {
                "path": "/download",
                "endpoint": self.api_download,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "直推磁力或种子至选定下载器（绕过 MP 整理链）",
            },
            {
                "path": "/downloader/tasks",
                "endpoint": self.api_downloader_tasks,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "获取下载器实时任务进度与全局速率",
            },
            {
                "path": "/downloader/action",
                "endpoint": self.api_downloader_action,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "控制下载器任务（暂停/恢复/删除/汇报/改做种限制）",
            },
            {
                "path": "/downloader/files",
                "endpoint": self.api_downloader_files,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "查看指定下载任务内的文件列表",
            },
            {
                "path": "/downloader/cleanup-completed",
                "endpoint": self.api_downloader_cleanup_completed,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "立即移出已完成且带本插件标签的任务（不做种，保留文件）",
            },
            # 向后兼容 v1.x 路径别名
            {
                "path": "/qb/tasks",
                "endpoint": self.api_downloader_tasks,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "兼容别名：获取下载器任务进度",
            },
            {
                "path": "/qb/action",
                "endpoint": self.api_downloader_action,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "兼容别名：控制下载器任务",
            },
            {
                "path": "/qb/files",
                "endpoint": self.api_downloader_files,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "兼容别名：查看任务文件列表",
            },
            {
                "path": "/qb/cleanup-completed",
                "endpoint": self.api_downloader_cleanup_completed,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "兼容别名：移出已完成任务并保留文件",
            },
        ]

    # ------------------------------------------------------------------
    # 索引源与下载器解析（完全可配置，支持复用 JackettBridge 与 MP 下载器）
    # ------------------------------------------------------------------

    def _resolve_indexer_connection(self) -> Tuple[str, str, str, List[Dict[str, str]]]:
        """解析当前索引源类型、地址、API Key 与用户已配置索引器列表。"""
        if self._indexer_backend == "prowlarr":
            host = self._prowlarr_host
            api_key = self._prowlarr_api_key
            catalog: List[Dict[str, str]] = []
            if host and api_key:
                try:
                    backend = create_indexer_backend("prowlarr", host, api_key, self._search_timeout)
                    catalog = backend.list_indexers(timeout=8)
                except Exception:
                    pass
            return "prowlarr", host, api_key, catalog

        # Jackett 模式：留空时兼容自动复用 JackettBridge 配置
        host = self._jackett_host
        api_key = self._jackett_api_key
        catalog = []
        jb_cfg: Dict[str, Any] = {}
        if not host or not api_key:
            try:
                jb_cfg = self.get_config("JackettBridge") or {}
            except Exception:
                jb_cfg = {}
            if not jb_cfg and SystemConfigOper:
                for key in ("plugin.JackettBridge", "JackettBridge"):
                    try:
                        val = SystemConfigOper().get(key)
                        if isinstance(val, dict) and val:
                            jb_cfg = val
                            break
                    except Exception:
                        pass

        if isinstance(jb_cfg, dict) and jb_cfg:
            if not host:
                host = str(jb_cfg.get("host") or "").strip().rstrip("/")
            if not api_key:
                api_key = str(jb_cfg.get("api_key") or "").strip()
            raw_cat = jb_cfg.get("indexer_catalog") or []
            if isinstance(raw_cat, list):
                for item in raw_cat:
                    if isinstance(item, dict) and item.get("value"):
                        catalog.append(
                            {
                                "id": str(item["value"]),
                                "name": str(item.get("title") or item["value"]),
                            }
                        )

        if host and not self._jackett_host:
            parsed = urllib.parse.urlparse(host)
            if parsed.port in (9117, None):
                if self._resolved_internal_host is None:
                    try:
                        socket.getaddrinfo("jackett", 9117)
                        self._resolved_internal_host = "http://jackett:9117"
                    except Exception:
                        self._resolved_internal_host = host
                host = self._resolved_internal_host

        if not host:
            host = "http://jackett:9117"

        if api_key:
            try:
                backend = create_indexer_backend("jackett", host, api_key, self._search_timeout)
                live = backend.list_indexers(timeout=8)
                if live:
                    catalog = live
            except Exception:
                pass

        return "jackett", host, api_key, catalog

    def _list_available_downloaders(self) -> List[Dict[str, Any]]:
        """读取 MoviePilot 中已启用的 qBittorrent / Transmission 下载器实例列表。"""
        if not SystemConfigOper or not SystemConfigKey:
            return []
        raw = SystemConfigOper().get(SystemConfigKey.Downloaders) or []
        supported: List[Dict[str, Any]] = []
        for entry in raw:
            if not isinstance(entry, dict):
                continue
            dtype = str(entry.get("type") or "").strip().lower()
            if dtype not in ("qbittorrent", "transmission"):
                continue
            if not entry.get("enabled", True):
                continue
            supported.append(entry)
        return supported

    def _resolve_downloader_entry(self, requested_name: Optional[str] = None) -> Dict[str, Any]:
        """按请求实例名、插件默认实例名或系统默认标记选择目标下载器配置。"""
        entries = self._list_available_downloaders()
        if not entries:
            raise RuntimeError("MoviePilot 中未找到已启用的 qBittorrent 或 Transmission 下载器")

        target_name = str(requested_name or self._downloader_name or "").strip()
        if target_name:
            for entry in entries:
                if str(entry.get("name") or "").strip() == target_name:
                    return entry

        for entry in entries:
            if entry.get("default"):
                return entry
        return entries[0]

    def _resolve_downloader_client(self, requested_name: Optional[str] = None):
        """创建目标下载器客户端实例。"""
        entry = self._resolve_downloader_entry(requested_name)
        return create_downloader_client(entry, timeout=12), entry

    def _default_active_indexers(self, catalog: List[Dict[str, str]]) -> List[str]:
        """计算默认选中的索引器 ID 列表（无硬编码排除表，仅尊重用户配置）。"""
        avail = {x["id"] for x in catalog}
        excluded = set(self._excluded_indexers)
        if self._default_indexers:
            return [i for i in self._default_indexers if i in avail and i not in excluded]
        return sorted(i for i in avail if i not in excluded)

    # ------------------------------------------------------------------
    # 搜索与合并排序核心
    # ------------------------------------------------------------------

    def _search_resources(
        self,
        keyword: str,
        category: str = "all",
        indexers: Optional[List[str]] = None,
        min_seeders: int = 0,
        sort_by: Optional[str] = None,
        limit: Optional[int] = None,
        prefer_chinese: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """并发检索用户选中的索引器，按 infohash 去重合并并排序。"""
        keyword = (keyword or "").strip()
        if not keyword:
            return {"success": False, "message": "请输入搜索关键词", "results": [], "stats": []}

        btype, host, api_key, catalog = self._resolve_indexer_connection()
        if not api_key or not host:
            label = "Prowlarr" if btype == "prowlarr" else "Jackett"
            return {
                "success": False,
                "message": f"未配置 {label} 地址或 API Key，请在插件设置中填写",
                "results": [],
                "stats": [],
            }

        name_map = {x["id"]: x["name"] for x in catalog}
        selected_ids = [i for i in (indexers or []) if i] or self._default_active_indexers(catalog)
        if not selected_ids:
            return {"success": False, "message": "未选中任何可用索引器，请先在索引源中添加并启用", "results": [], "stats": []}

        use_sort = str(sort_by or self._default_sort or "seeders").strip().lower()
        use_prefer_cn = self._prefer_chinese_default if prefer_chinese is None else bool(prefer_chinese)
        per_limit = max(5, min(100, int(limit or self._result_limit)))
        backend = create_indexer_backend(btype, host, api_key, self._search_timeout)

        raw_items: List[Dict[str, Any]] = []
        stats: List[Dict[str, Any]] = []
        t0 = time.monotonic()

        with concurrent.futures.ThreadPoolExecutor(max_workers=min(10, len(selected_ids))) as pool:
            futs = {
                pool.submit(
                    backend.query_indexer,
                    iid,
                    name_map.get(iid, iid),
                    keyword,
                    category or "all",
                    per_limit,
                    self._search_timeout,
                ): iid
                for iid in selected_ids
            }
            try:
                for fut in concurrent.futures.as_completed(futs, timeout=self._search_budget):
                    rows, st = fut.result()
                    raw_items.extend(rows)
                    stats.append(st)
            except concurrent.futures.TimeoutError:
                for fut, iid in futs.items():
                    if not fut.done():
                        fut.cancel()
                        stats.append(
                            {
                                "id": iid,
                                "name": name_map.get(iid, iid),
                                "ok": False,
                                "count": 0,
                                "ms": self._search_budget * 1000,
                                "error": "总超时取消",
                            }
                        )

        merged: Dict[str, Dict[str, Any]] = {}
        for item in raw_items:
            if item["seeders"] < max(0, int(min_seeders or 0)):
                continue
            norm_title = re.sub(r"\s+", " ", item["title"].lower())
            key = item["infohash"] or f"t:{norm_title}:{item['size'] // (1024 * 1024)}"
            if key not in merged:
                merged[key] = dict(item)
            else:
                cur = merged[key]
                for site in item["sites"]:
                    if site not in cur["sites"]:
                        cur["sites"].append(site)
                if item["seeders"] > cur["seeders"]:
                    cur["seeders"] = item["seeders"]
                    cur["leechers"] = item["leechers"]
                    cur["peers"] = item["peers"]
                    cur["download_url"] = item["download_url"]
                    cur["site"] = item["site"]
                if not cur["magnet"] and item["magnet"]:
                    cur["magnet"] = item["magnet"]
                if not cur["details_url"] and item["details_url"]:
                    cur["details_url"] = item["details_url"]
                if cur["size"] <= 0 and item["size"] > 0:
                    cur["size"] = item["size"]
                    cur["size_text"] = item["size_text"]
                if item.get("is_chinese"):
                    cur["is_chinese"] = True
                if cur.get("file_type") == "other" and item.get("file_type") != "other":
                    cur["file_type"] = item["file_type"]
                    cur["file_type_label"] = item["file_type_label"]

        final_list = list(merged.values())

        def _sort_key(x: Dict[str, Any]) -> Tuple[Any, ...]:
            if use_sort == "size":
                base = (x["size"], x["seeders"])
            elif use_sort == "pubdate":
                base = (x["pubdate_ts"], x["seeders"])
            else:
                base = (x["seeders"], x["peers"], x["pubdate_ts"])
            return ((1 if x.get("is_chinese") else 0,) + base) if use_prefer_cn else base

        final_list.sort(key=_sort_key, reverse=True)
        stats.sort(key=lambda x: (not x["ok"], -x["count"], x["ms"]))
        elapsed_ms = int((time.monotonic() - t0) * 1000)
        return {
            "success": True,
            "message": "",
            "backend": btype,
            "keyword": keyword,
            "category": category,
            "prefer_chinese": use_prefer_cn,
            "raw_count": len(raw_items),
            "count": len(final_list),
            "elapsed_ms": elapsed_ms,
            "results": final_list,
            "stats": stats,
        }

    # ------------------------------------------------------------------
    # REST API Endpoints
    # ------------------------------------------------------------------

    def api_crypto_pubkey(self) -> Dict[str, Any]:
        """返回服务端当前临时 X25519 公钥，供前端建立端到端加密信封。"""
        return {"success": True, "data": self._e2ee.pubkey_info()}

    def api_status(self) -> Dict[str, Any]:
        """返回插件状态、索引器清单、可用下载器实例与默认配置。"""
        btype, host, api_key, catalog = self._resolve_indexer_connection()
        defaults = self._default_active_indexers(catalog)
        dl_entries = self._list_available_downloaders()
        downloaders_summary = [
            {
                "name": str(e.get("name") or e.get("type")),
                "type": str(e.get("type") or ""),
                "default": bool(e.get("default", False)),
            }
            for e in dl_entries
        ]
        dl_ok = False
        dl_error = ""
        active_dl_name = ""
        active_dl_type = ""
        try:
            client, chosen = self._resolve_downloader_client()
            client.transfer_info()
            dl_ok = True
            active_dl_name = str(chosen.get("name") or chosen.get("type"))
            active_dl_type = str(chosen.get("type") or "")
        except Exception as exc:
            dl_error = str(exc)[:120]

        return {
            "success": True,
            "data": {
                "enabled": self._enabled,
                "version": self.plugin_version,
                "e2ee_enabled": self._e2ee.active,
                "e2ee_key_id": self._e2ee.key_id,
                "indexer_backend": btype,
                "indexer_host": host,
                "indexer_configured": bool(api_key and host),
                "jackett_host": host if btype == "jackett" else self._jackett_host,
                "jackett_configured": bool(api_key and host) if btype == "jackett" else False,
                "indexers": catalog,
                "default_indexers": defaults,
                "excluded_indexers": list(self._excluded_indexers),
                "default_save_path": self._default_save_path,
                "base_root": self._base_root,
                "preset_save_paths": list(self._preset_save_paths),
                "downloaders": downloaders_summary,
                "active_downloader": active_dl_name,
                "active_downloader_type": active_dl_type,
                "default_tag": self._default_tag,
                "default_seeding_limit": self._default_seeding_limit,
                "auto_remove_completed": self._auto_remove_completed,
                "prefer_chinese_default": self._prefer_chinese_default,
                "default_sort": self._default_sort,
                "downloader_ok": dl_ok,
                "downloader_error": dl_error,
                "qb_ok": dl_ok,
                "qb_error": dl_error,
            },
        }

    def api_preflight(self) -> Dict[str, Any]:
        """执行运行环境自检并返回各项目检查状态与修复建议。"""
        btype, host, api_key, _ = self._resolve_indexer_connection()

        def _list_idx():
            backend = create_indexer_backend(btype, host, api_key, self._search_timeout)
            return backend.list_indexers(timeout=8)

        def _get_dl():
            client, _ = self._resolve_downloader_client()
            return client

        report = run_preflight(
            mp_version=str(APP_VERSION or ""),
            e2ee_available=self._e2ee.available,
            e2ee_enabled=self._e2ee.active,
            indexer_backend_type=btype,
            indexer_host=host,
            indexer_api_key_set=bool(api_key),
            list_indexers_fn=_list_idx,
            downloader_name=self._downloader_name,
            get_downloader_client_fn=_get_dl,
            default_save_path=self._default_save_path,
            download_tag=self._default_tag,
        )
        return {"success": True, "data": report}

    def api_benchmark_indexers(self, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """使用合法公开测试词并发检测所有已配置索引器的连通性与响应速度。"""
        body = payload if isinstance(payload, dict) else {}
        probe_kw = str(body.get("keyword") or "ubuntu").strip() or "ubuntu"
        btype, host, api_key, catalog = self._resolve_indexer_connection()
        if not api_key or not host:
            return {"success": False, "message": "未配置索引源地址或 API Key"}
        if not catalog:
            return {"success": False, "message": "未检测到已配置的索引器"}
        backend = create_indexer_backend(btype, host, api_key, self._search_timeout)
        stats = benchmark_indexers(backend, catalog, probe_keyword=probe_kw, timeout=10)
        ok_count = sum(1 for s in stats if s["ok"])
        return {
            "success": True,
            "data": {
                "probe_keyword": probe_kw,
                "total": len(stats),
                "ok_count": ok_count,
                "stats": stats,
            },
        }

    def api_get_config(self) -> Dict[str, Any]:
        """返回当前插件配置（敏感 API Key 脱敏为占位符）与可用下载器列表。"""
        cfg = self._current_config()
        j_set = bool(cfg.get("jackett_api_key"))
        p_set = bool(cfg.get("prowlarr_api_key"))
        cfg["jackett_api_key"] = SECRET_MASK if j_set else ""
        cfg["prowlarr_api_key"] = SECRET_MASK if p_set else ""
        cfg["jackett_api_key_set"] = j_set
        cfg["prowlarr_api_key_set"] = p_set
        dl_entries = self._list_available_downloaders()
        cfg["available_downloaders"] = [
            {
                "name": str(e.get("name") or e.get("type")),
                "type": str(e.get("type") or ""),
                "default": bool(e.get("default", False)),
            }
            for e in dl_entries
        ]
        return {"success": True, "data": cfg}

    def api_save_config(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """校验并持久化保存插件配置，立即重新初始化生效（支持 E2EE）。"""
        if not isinstance(payload, dict):
            return {"success": False, "message": "无效请求体"}
        try:
            data, session_key = self._e2ee.unwrap_request(payload)
        except Exception:
            return {
                "success": False,
                "code": "e2ee_decrypt_failed",
                "message": "加密配置解密失败，请刷新页面公钥后重试",
            }

        def _reply(obj: Dict[str, Any]) -> Dict[str, Any]:
            return self._e2ee.wrap_response(obj, session_key)

        cur = self._current_config()
        try:
            backend = str(data.get("indexer_backend", cur["indexer_backend"]) or "jackett").strip().lower()
            if backend not in ("jackett", "prowlarr"):
                raise ValueError("不支持的索引源类型，仅支持 jackett 或 prowlarr")

            jackett_host = validate_http_url(data.get("jackett_host", cur["jackett_host"]))
            prowlarr_host = validate_http_url(data.get("prowlarr_host", cur["prowlarr_host"]))

            raw_j_key = str(data.get("jackett_api_key", SECRET_MASK)).strip()
            jackett_api_key = cur["jackett_api_key"] if raw_j_key == SECRET_MASK else raw_j_key
            raw_p_key = str(data.get("prowlarr_api_key", SECRET_MASK)).strip()
            prowlarr_api_key = cur["prowlarr_api_key"] if raw_p_key == SECRET_MASK else raw_p_key

            default_save_path = sanitize_save_path(
                str(data.get("default_save_path", cur["default_save_path"])),
                DEFAULT_SAVE_PATH,
            )
            base_root = sanitize_save_path(
                str(data.get("base_root", cur["base_root"])),
                DEFAULT_BASE_ROOT,
            )
            raw_presets = _parse_str_list(data.get("preset_save_paths", cur["preset_save_paths"]))
            preset_save_paths: List[str] = []
            for p in raw_presets:
                sp = sanitize_save_path(p)
                if sp not in preset_save_paths:
                    preset_save_paths.append(sp)
            if default_save_path not in preset_save_paths:
                preset_save_paths.insert(0, default_save_path)

            default_tag = str(data.get("default_tag", cur["default_tag"]) or DEFAULT_TAG).strip()
            if len(default_tag) > 32 or any(ch in default_tag for ch in (",", "\r", "\n", "\x00", "\t")):
                raise ValueError("标签长度不超过 32 位且不能包含逗号或换行符")

            cron_expr = str(data.get("auto_remove_cron", cur["auto_remove_cron"]) or "*/1 * * * *").strip()
            if not _CRON_SIMPLE_RE.match(cron_expr):
                raise ValueError("自动移种 Cron 表达式格式非法（需要 5 段）")
            try:
                from apscheduler.triggers.cron import CronTrigger

                CronTrigger.from_crontab(cron_expr)
            except ImportError:
                pass
            except Exception as exc:
                raise ValueError(f"Cron 表达式无效: {exc}")

            default_sort = str(data.get("default_sort", cur["default_sort"]) or "seeders").strip().lower()
            if default_sort not in ("seeders", "size", "pubdate"):
                default_sort = "seeders"

            new_cfg = {
                "enabled": bool(data.get("enabled", cur["enabled"])),
                "indexer_backend": backend,
                "jackett_host": jackett_host,
                "jackett_api_key": jackett_api_key,
                "prowlarr_host": prowlarr_host,
                "prowlarr_api_key": prowlarr_api_key,
                "default_save_path": default_save_path,
                "base_root": base_root,
                "preset_save_paths": preset_save_paths,
                "downloader_name": str(data.get("downloader_name", cur["downloader_name"]) or "").strip(),
                "default_tag": default_tag,
                "default_seeding_limit": to_int(data.get("default_seeding_limit", cur["default_seeding_limit"]), 0),
                "auto_remove_completed": bool(data.get("auto_remove_completed", cur["auto_remove_completed"])),
                "auto_remove_cron": cron_expr,
                "search_timeout": max(5, min(60, to_int(data.get("search_timeout", cur["search_timeout"]), 18))),
                "search_budget": max(8, min(90, to_int(data.get("search_budget", cur["search_budget"]), 25))),
                "result_limit": max(10, min(100, to_int(data.get("result_limit", cur["result_limit"]), 50))),
                "default_indexers": _parse_str_list(data.get("default_indexers", cur["default_indexers"])),
                "excluded_indexers": _parse_str_list(data.get("excluded_indexers", cur["excluded_indexers"])),
                "enable_e2ee": bool(data.get("enable_e2ee", cur["enable_e2ee"])),
                "prefer_chinese_default": bool(data.get("prefer_chinese_default", cur["prefer_chinese_default"])),
                "default_sort": default_sort,
            }
        except ValueError as exc:
            return _reply({"success": False, "message": str(exc)})

        try:
            self.update_config(new_cfg)
        except Exception as exc:
            logger.warn(f"【{self.plugin_name}】持久化配置异常：{type(exc).__name__}")
        self.init_plugin(new_cfg)
        return _reply(
            {
                "success": True,
                "message": "配置已保存并立即生效",
                "data": {"e2ee_enabled": self._e2ee.active, "e2ee_key_id": self._e2ee.key_id},
            }
        )

    def api_search(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """处理前端资源搜索请求（支持应用层端到端加密信封）。"""
        try:
            data, session_key = self._e2ee.unwrap_request(payload)
        except Exception:
            return {
                "success": False,
                "code": "e2ee_decrypt_failed",
                "message": "加密参数解密失败，请刷新页面公钥后重试",
            }
        keyword = str(data.get("keyword") or "").strip()
        if len(keyword) > 200:
            return self._e2ee.wrap_response(
                {"success": False, "message": "搜索关键词长度不能超过 200 个字符", "results": [], "stats": []},
                session_key,
            )
        raw_idx = data.get("indexers")
        idx_list = _parse_str_list(raw_idx)
        prefer_cn_raw = data.get("prefer_chinese", self._prefer_chinese_default)
        if isinstance(prefer_cn_raw, str):
            prefer_chinese = prefer_cn_raw.lower() not in ("0", "false", "no", "off")
        else:
            prefer_chinese = bool(prefer_cn_raw)

        res = self._search_resources(
            keyword=keyword,
            category=str(data.get("category") or "all"),
            indexers=idx_list or None,
            min_seeders=to_int(data.get("min_seeders", 0), 0),
            sort_by=str(data.get("sort_by") or self._default_sort),
            limit=to_int(data.get("limit", 0), 0) or None,
            prefer_chinese=prefer_chinese,
        )
        return self._e2ee.wrap_response(res, session_key)

    def api_dirs(self) -> Dict[str, Any]:
        """列出预设目录与默认根目录下可见的子目录。"""
        dirs: List[str] = list(self._preset_save_paths)
        if self._default_save_path not in dirs:
            dirs.insert(0, self._default_save_path)
        root = self._base_root
        try:
            if os.path.isdir(root):
                for entry in sorted(os.listdir(root)):
                    if entry.startswith("."):
                        continue
                    full = os.path.join(root, entry)
                    if os.path.isdir(full) and full not in dirs:
                        dirs.append(full)
        except Exception as exc:
            logger.warn(f"【{self.plugin_name}】读取目录列表失败：{type(exc).__name__}")
        return {
            "success": True,
            "data": {
                "base_root": root,
                "default_save_path": self._default_save_path,
                "preset_save_paths": list(self._preset_save_paths),
                "dirs": dirs,
            },
        }

    def api_download(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """直推磁力或种子至选定下载器（绕过 MP 整理链，支持端到端加密）。"""
        if not isinstance(payload, dict):
            return {"success": False, "message": "无效请求体"}
        try:
            data, session_key = self._e2ee.unwrap_request(payload)
        except Exception:
            return {
                "success": False,
                "code": "e2ee_decrypt_failed",
                "message": "加密下载参数解密失败，请刷新页面公钥后重试",
            }
        try:
            url = validate_download_url(str(data.get("url") or data.get("download_url") or ""))
            save_path = sanitize_save_path(
                str(data.get("save_path") or self._default_save_path),
                self._default_save_path,
            )
        except ValueError as exc:
            return self._e2ee.wrap_response({"success": False, "message": str(exc)}, session_key)

        tag = str(data.get("tag") if data.get("tag") is not None else self._default_tag).strip()
        seeding_limit = to_int(
            data.get("seeding_time_limit") if data.get("seeding_time_limit") is not None else self._default_seeding_limit,
            self._default_seeding_limit,
        )
        paused = bool(data.get("paused", False))
        sequential = bool(data.get("sequential", False))
        downloader_name = str(data.get("downloader") or self._downloader_name or "").strip() or None

        try:
            if save_path.startswith(self._base_root) and not os.path.exists(save_path):
                os.makedirs(save_path, exist_ok=True)
        except Exception as exc:
            logger.warn(f"【{self.plugin_name}】预创建目录提示：{type(exc).__name__}")

        try:
            client, chosen = self._resolve_downloader_client(downloader_name)
            resp_text = client.add_torrent(
                url=url,
                save_path=save_path,
                tag=tag,
                seeding_time_limit=seeding_limit,
                paused=paused,
                sequential=sequential,
            )
            ok = resp_text.lower().startswith("ok") or resp_text == ""
            dl_display = str(chosen.get("name") or chosen.get("type"))
            resp = {
                "success": ok,
                "message": f"已直推 {dl_display}" if ok else f"{dl_display} 返回: {resp_text}",
                "data": {
                    "downloader": dl_display,
                    "save_path": save_path,
                    "tag": tag,
                    "seeding_time_limit": seeding_limit,
                    "paused": paused,
                    "response": resp_text,
                },
            }
            return self._e2ee.wrap_response(resp, session_key)
        except Exception as exc:
            logger.error(f"【{self.plugin_name}】直推下载器失败：{type(exc).__name__}")
            return self._e2ee.wrap_response(
                {"success": False, "message": f"直推下载器失败：{redact_secrets(exc)}"},
                session_key,
            )

    def api_downloader_tasks(self, tag: str = "ALL", downloader: str = "") -> Dict[str, Any]:
        """读取指定下载器的实时任务列表与全局速率。"""
        try:
            client, chosen = self._resolve_downloader_client(downloader or None)
            raw_tasks = client.list_torrents(tag=tag)
            tinfo = client.transfer_info()
            items = [normalize_task_row(t) for t in raw_tasks]
            items.sort(key=lambda x: x["added_on"], reverse=True)
            return {
                "success": True,
                "data": {
                    "downloader": str(chosen.get("name") or chosen.get("type")),
                    "downloader_type": str(chosen.get("type") or ""),
                    "items": items,
                    "transfer": {
                        "dl_speed": to_int(tinfo.get("dl_info_speed"), 0),
                        "dl_speed_text": f"{format_bytes(tinfo.get('dl_info_speed'))}/s",
                        "up_speed": to_int(tinfo.get("up_info_speed"), 0),
                        "up_speed_text": f"{format_bytes(tinfo.get('up_info_speed'))}/s",
                        "connection_status": tinfo.get("connection_status", ""),
                    },
                },
            }
        except Exception as exc:
            return {"success": False, "message": f"读取下载器任务失败：{exc}"}

    def api_downloader_action(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """控制下载器任务（pause/resume/delete/reannounce/set_seeding_limit）。"""
        if not isinstance(payload, dict):
            return {"success": False, "message": "无效请求体"}
        action = str(payload.get("action") or "").strip().lower()
        raw_hashes = payload.get("hashes") or []
        if isinstance(raw_hashes, str):
            raw_hashes = [h.strip() for h in raw_hashes.split(",") if h.strip()]
        downloader = str(payload.get("downloader") or "").strip() or None
        if not action or not raw_hashes:
            return {"success": False, "message": "缺少 action 或 hashes"}
        try:
            hashes = validate_hashes(raw_hashes)
            client, _ = self._resolve_downloader_client(downloader)
            if action == "pause":
                client.pause(hashes)
                msg = "已暂停任务"
            elif action == "resume":
                client.resume(hashes)
                msg = "已恢复任务"
            elif action == "delete":
                delete_files = bool(payload.get("delete_files", False))
                if delete_files and payload.get("confirm_delete_files") is not True:
                    return {
                        "success": False,
                        "message": "删除磁盘文件需要二次确认（confirm_delete_files=true）",
                    }
                client.delete(hashes, delete_files=delete_files)
                msg = "已删除任务及磁盘文件" if delete_files else "已移除任务（文件已保留）"
            elif action == "reannounce":
                client.reannounce(hashes)
                msg = "已重新汇报 Tracker"
            elif action == "set_seeding_limit":
                limit = to_int(payload.get("seeding_time_limit", 0), 0)
                client.set_seeding_limit(hashes, limit)
                msg = f"已更新做种限制为 {limit} 分钟"
            else:
                return {"success": False, "message": f"不支持的动作: {action}"}
            return {"success": True, "message": msg}
        except Exception as exc:
            return {"success": False, "message": f"操作失败：{exc}"}

    def cleanup_completed_direct_tasks(self) -> Dict[str, Any]:
        """检查并移出已完成且带本插件标签的任务（强制 delete_files=False 保留文件）。"""
        target_tag = self._default_tag or DEFAULT_TAG
        try:
            client, _ = self._resolve_downloader_client()
            raw_tasks = client.list_torrents(tag=target_tag)
            to_remove = select_completed_removable_hashes(
                raw_tasks=raw_tasks,
                target_tag=target_tag,
                exclude_tags=["MOVIEPILOT"],
            )
            if to_remove:
                client.delete(to_remove, delete_files=False)
                logger.info(f"【{self.plugin_name}】已自动移种留文件：{len(to_remove)} 个已完成 {target_tag} 任务")
            return {
                "success": True,
                "removed": len(to_remove),
                "hashes": to_remove,
                "message": f"已移出 {len(to_remove)} 个已完成任务（文件已保留）" if to_remove else "暂无需要清理的已完成任务",
            }
        except Exception as exc:
            logger.warn(f"【{self.plugin_name}】自动移种检查异常：{type(exc).__name__}")
            return {"success": False, "removed": 0, "hashes": [], "message": f"清理失败：{exc}"}

    def api_downloader_cleanup_completed(self) -> Dict[str, Any]:
        """手动触发已完成直下任务的移种留文件清理。"""
        return self.cleanup_completed_direct_tasks()

    def api_downloader_files(self, hash: str = "", downloader: str = "") -> Dict[str, Any]:
        """读取指定下载任务的内部文件清单。"""
        if not hash:
            return {"success": False, "message": "缺少 hash 参数"}
        try:
            client, _ = self._resolve_downloader_client(downloader or None)
            files = client.get_files(hash)
            items = [
                {
                    "index": to_int(f.get("index"), 0),
                    "name": f.get("name", ""),
                    "size": to_int(f.get("size"), 0),
                    "size_text": format_bytes(f.get("size")),
                    "progress": round(float(f.get("progress") or 0) * 100, 1),
                    "priority": to_int(f.get("priority"), 1),
                }
                for f in files
            ]
            return {"success": True, "data": {"items": items}}
        except Exception as exc:
            return {"success": False, "message": f"读取任务文件失败：{exc}"}

    # ------------------------------------------------------------------
    # MoviePilot 工作流动作与智能体 / MCP 工具
    # ------------------------------------------------------------------

    def get_actions(self) -> List[Dict[str, Any]]:
        """注册可被 MoviePilot 工作流调用的通用搜索与直推下载动作。"""
        return [
            {
                "id": "direct_search_resources",
                "name": "通用资源直搜（按做种数排序）",
                "func": self._workflow_search,
                "kwargs": {
                    "keyword": "",
                    "category": "all",
                    "min_seeders": 1,
                },
            },
            {
                "id": "direct_download_resource",
                "name": "直推下载器（隔离整理链）",
                "func": self._workflow_download,
                "kwargs": {
                    "url": "",
                    "save_path": DEFAULT_SAVE_PATH,
                    "tag": DEFAULT_TAG,
                    "seeding_time_limit": 0,
                },
            },
        ]

    def _workflow_search(self, action_content: Any, **kwargs) -> Tuple[bool, Any]:
        """工作流动作：执行通用资源搜索。"""
        keyword = str(kwargs.get("keyword") or "").strip()
        if not keyword:
            return False, action_content
        res = self._search_resources(
            keyword=keyword,
            category=str(kwargs.get("category") or "all"),
            min_seeders=to_int(kwargs.get("min_seeders", 0), 0),
        )
        if not res.get("success"):
            return False, action_content
        logger.info(f"【{self.plugin_name}】工作流检索完成，命中 {res.get('count', 0)} 条资源")
        return True, action_content

    def _workflow_download(self, action_content: Any, **kwargs) -> Tuple[bool, Any]:
        """工作流动作：直推资源至下载器。"""
        url = str(kwargs.get("url") or "").strip()
        if not url:
            return False, action_content
        res = self.api_download(
            {
                "url": url,
                "save_path": kwargs.get("save_path") or self._default_save_path,
                "tag": kwargs.get("tag") or self._default_tag,
                "seeding_time_limit": kwargs.get("seeding_time_limit", self._default_seeding_limit),
            }
        )
        return bool(res.get("success")), action_content

    def get_agent_tools(self) -> List[Any]:
        """注册供 MoviePilot 智能体与 MCP 调用的通用搜索与直推下载工具。"""
        if not self._enabled or MoviePilotTool is None or BaseModel is None or Field is None:
            return []

        plugin = self

        class SearchArgs(BaseModel):
            keyword: str = Field(..., description="要搜索的资源关键词")
            category: str = Field("all", description="分类: all/software/games/books/audio/movies/tv/anime")
            min_seeders: int = Field(0, description="最小做种数")

        class DirectSearchTool(MoviePilotTool):
            name: str = "direct_search_resources"
            description: str = "检索用户自配的 Jackett/Prowlarr 索引器并返回排序后的资源列表。"
            args_schema: Any = SearchArgs

            async def run(self, keyword: str, category: str = "all", min_seeders: int = 0, **kwargs) -> str:
                res = plugin._search_resources(keyword=keyword, category=category, min_seeders=min_seeders)
                top = (res.get("results") or [])[:15]
                return json.dumps(
                    {
                        "success": res.get("success"),
                        "count": res.get("count", 0),
                        "top_results": [
                            {
                                "title": r["title"],
                                "sites": r["sites"],
                                "size": r["size_text"],
                                "seeders": r["seeders"],
                                "download_url": r["download_url"],
                            }
                            for r in top
                        ],
                    },
                    ensure_ascii=False,
                )

        class DownloadArgs(BaseModel):
            url: str = Field(..., description="磁力链接或种子 URL")
            save_path: str = Field(DEFAULT_SAVE_PATH, description="目标保存目录")
            tag: str = Field(DEFAULT_TAG, description="下载器标签，默认 DIRECT")
            seeding_time_limit: int = Field(0, description="做种时间限制（分钟），0=下完即移种留文件，-1=不限")

        class DirectDownloadTool(MoviePilotTool):
            name: str = "direct_download_resource"
            description: str = "将磁力或种子直接推送至配置的下载器，与 MoviePilot 影视整理链隔离。"
            args_schema: Any = DownloadArgs

            async def run(
                self,
                url: str,
                save_path: str = DEFAULT_SAVE_PATH,
                tag: str = DEFAULT_TAG,
                seeding_time_limit: int = 0,
                **kwargs,
            ) -> str:
                res = plugin.api_download(
                    {
                        "url": url,
                        "save_path": save_path,
                        "tag": tag,
                        "seeding_time_limit": seeding_time_limit,
                    }
                )
                return json.dumps(res, ensure_ascii=False)

        class PreflightArgs(BaseModel):
            """环境自检工具无需额外参数。"""

        class DirectPreflightTool(MoviePilotTool):
            name: str = "direct_preflight_check"
            description: str = "只读检查 DirectResourceSearch 的版本、加密库、索引源连通性、下载器连通性与默认保存目录状态。"
            args_schema: Any = PreflightArgs

            async def run(self, **kwargs) -> str:
                res = plugin.api_preflight()
                return json.dumps(res, ensure_ascii=False)

        return [DirectPreflightTool, DirectSearchTool, DirectDownloadTool]
