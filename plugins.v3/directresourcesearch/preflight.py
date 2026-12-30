# -*- coding: utf-8 -*-
"""
环境自检模块。

用于在插件安装后帮助用户快速排查 MoviePilot 版本、加密库、索引源连通性、
下载器连通性以及默认保存目录映射是否正常。
"""

import os
from typing import Any, Callable, Dict, List

try:
    from .downloaders import sanitize_save_path
except ImportError:
    from downloaders import sanitize_save_path


def _check_item(check_id: str, title: str, status: str, detail: str, hint: str = "") -> Dict[str, str]:
    """构造单条环境自检结果（status: ok / warn / error）。"""
    return {
        "id": check_id,
        "title": title,
        "status": status,
        "detail": detail,
        "hint": hint,
    }


def run_preflight(
    mp_version: str,
    e2ee_available: bool,
    e2ee_enabled: bool,
    indexer_backend_type: str,
    indexer_host: str,
    indexer_api_key_set: bool,
    list_indexers_fn: Callable[[], List[Dict[str, str]]],
    downloader_name: str,
    get_downloader_client_fn: Callable[[], Any],
    default_save_path: str,
    download_tag: str,
) -> Dict[str, Any]:
    """执行完整环境自检并返回分级状态汇总。"""
    checks: List[Dict[str, str]] = []

    # 1. MoviePilot 版本检查
    ver_text = str(mp_version or "").strip() or "unknown"
    if ver_text.startswith("v3.") or ver_text.startswith("3."):
        checks.append(_check_item("mp_version", "MoviePilot 版本", "ok", f"检测到 {ver_text}"))
    elif ver_text == "unknown":
        checks.append(
            _check_item(
                "mp_version",
                "MoviePilot 版本",
                "warn",
                "未能读取主程序版本号",
                "插件目标兼容范围为 MoviePilot V3 (>=3.3.0,<4.0.0)。",
            )
        )
    else:
        checks.append(
            _check_item(
                "mp_version",
                "MoviePilot 版本",
                "warn",
                f"当前版本 {ver_text} 不在声明范围 >=3.3.0,<4.0.0 内",
                "请确认主程序为 MoviePilot V3。",
            )
        )

    # 2. E2EE 加密库检查
    if e2ee_available:
        state = "已启用" if e2ee_enabled else "可用（当前配置已关闭）"
        checks.append(_check_item("crypto", "端到端加密 (cryptography)", "ok", state))
    else:
        checks.append(
            _check_item(
                "crypto",
                "端到端加密 (cryptography)",
                "warn",
                "未检测到 cryptography 库，将回退普通 JSON 请求",
                "如在纯 HTTP 内网环境需要加密，请确认宿主 Python 环境包含 cryptography。",
            )
        )

    # 3. 索引源连通性与数量检查
    label = "Prowlarr" if indexer_backend_type == "prowlarr" else "Jackett"
    if not indexer_api_key_set or not indexer_host:
        checks.append(
            _check_item(
                "indexer",
                f"索引源 ({label})",
                "error",
                f"未配置 {label} 地址或 API Key",
                "请在插件设置中填写地址与 API Key，或在 Jackett 模式下安装并配置 JackettBridge。",
            )
        )
    else:
        try:
            catalog = list_indexers_fn()
            if catalog:
                checks.append(
                    _check_item(
                        "indexer",
                        f"索引源 ({label})",
                        "ok",
                        f"连接正常，已发现 {len(catalog)} 个已启用索引器",
                    )
                )
            else:
                checks.append(
                    _check_item(
                        "indexer",
                        f"索引源 ({label})",
                        "warn",
                        f"已连接 {label}，但未检测到已启用的索引器",
                        f"请先在 {label} 中自行添加并启用至少一个索引器。",
                    )
                )
        except Exception as exc:
            checks.append(
                _check_item(
                    "indexer",
                    f"索引源 ({label})",
                    "error",
                    f"无法连接 {label}: {str(exc)[:120]}",
                    "请检查容器网络、地址端口与 API Key 是否正确。",
                )
            )

    # 4. 下载器连通性与版本检查
    try:
        client = get_downloader_client_fn()
        dl_ver = ""
        try:
            dl_ver = client.get_version()
        except Exception:
            client.transfer_info()
        dtype = getattr(client, "client_type", "unknown")
        display_name = downloader_name or dtype
        ver_suffix = f" ({dl_ver})" if dl_ver else ""
        checks.append(
            _check_item(
                "downloader",
                f"下载器 ({display_name})",
                "ok",
                f"{dtype}{ver_suffix} 连接正常，支持标签隔离 ({download_tag or 'DIRECT'})",
            )
        )
    except Exception as exc:
        checks.append(
            _check_item(
                "downloader",
                "下载器连接",
                "error",
                f"连接失败: {str(exc)[:120]}",
                "请确认 MoviePilot 已启用 qBittorrent 或 Transmission 下载器且网络可达。",
            )
        )

    # 5. 默认保存路径安全与可见性检查
    try:
        safe_path = sanitize_save_path(default_save_path)
        if os.path.isdir(safe_path):
            writable = os.access(safe_path, os.W_OK)
            checks.append(
                _check_item(
                    "save_path",
                    "默认保存路径",
                    "ok" if writable else "warn",
                    f"{safe_path}（容器内{'可写' if writable else '存在但可能只读'}）",
                    "" if writable else "请检查 Docker 卷挂载权限，并确保下载器容器使用相同路径映射。",
                )
            )
        else:
            checks.append(
                _check_item(
                    "save_path",
                    "默认保存路径",
                    "warn",
                    f"{safe_path} 在 MoviePilot 容器内不可见",
                    "若该路径仅挂载在下载器容器内仍可正常下载；如需在插件内浏览子目录，请为 MoviePilot 与下载器挂载相同卷。",
                )
            )
    except Exception as exc:
        checks.append(
            _check_item(
                "save_path",
                "默认保存路径",
                "error",
                str(exc),
                "请使用绝对路径（例如 /downloads/direct），不要包含 ..。",
            )
        )

    has_error = any(c["status"] == "error" for c in checks)
    has_warn = any(c["status"] == "warn" for c in checks)
    overall = "error" if has_error else ("warn" if has_warn else "ok")
    return {
        "overall": overall,
        "checks": checks,
    }
