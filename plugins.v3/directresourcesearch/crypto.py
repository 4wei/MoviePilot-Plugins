# -*- coding: utf-8 -*-
"""
应用层端到端加密模块（X25519 + HKDF-SHA256 + ChaCha20-Poly1305）。

用于在纯 HTTP 内网环境中保护搜索关键词、下载链接与响应体，避免明文经过反代、网关或浏览器历史。
"""

import base64
import hashlib
import json
import os
from typing import Any, Dict, Optional, Tuple

try:
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    HAS_E2EE = True
except Exception:
    X25519PrivateKey = None
    X25519PublicKey = None
    ChaCha20Poly1305 = None
    SHA256 = None
    HKDF = None
    Encoding = None
    PublicFormat = None
    HAS_E2EE = False

E2EE_HKDF_INFO = b"drs-e2ee-v1"
E2EE_ALGORITHM = "X25519-HKDF-SHA256-ChaCha20Poly1305"
MAX_ENVELOPE_BYTES = 512 * 1024


class E2EEManager:
    """管理服务端临时 X25519 密钥对与请求/响应信封加解密。"""

    def __init__(self, enabled: bool = True) -> None:
        """初始化加密管理器并在可用时生成临时密钥对。"""
        self._enabled = bool(enabled)
        self._priv: Any = None
        self._pub_b64: str = ""
        self._key_id: str = ""
        if self._enabled:
            self.rotate()

    @property
    def available(self) -> bool:
        """返回底层 cryptography 加密能力是否可用。"""
        return bool(HAS_E2EE)

    @property
    def active(self) -> bool:
        """返回当前是否已启用并成功生成临时密钥对。"""
        return bool(self._enabled and HAS_E2EE and self._priv is not None and self._pub_b64)

    @property
    def pubkey_b64(self) -> str:
        """返回 Base64 编码的 X25519 原始公钥。"""
        return self._pub_b64

    @property
    def key_id(self) -> str:
        """返回当前公钥指纹短 ID（SHA-256 前 8 位十六进制）。"""
        return self._key_id

    def rotate(self) -> bool:
        """轮换临时 X25519 密钥对。"""
        self._priv = None
        self._pub_b64 = ""
        self._key_id = ""
        if not self._enabled or not HAS_E2EE:
            return False
        priv = X25519PrivateKey.generate()
        pub_bytes = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        self._priv = priv
        self._pub_b64 = base64.b64encode(pub_bytes).decode("ascii")
        self._key_id = hashlib.sha256(pub_bytes).hexdigest()[:8]
        return True

    def pubkey_info(self) -> Dict[str, Any]:
        """返回供前端握手接口使用的公钥元数据。"""
        return {
            "enabled": self.active,
            "alg": E2EE_ALGORITHM,
            "pubkey": self._pub_b64 if self.active else "",
            "key_id": self._key_id if self.active else "",
        }

    def derive_session_key(self, client_pub_b64: str) -> bytes:
        """根据客户端临时 X25519 公钥派生 32 字节会话密钥（HKDF-SHA256）。"""
        if not self.active:
            raise RuntimeError("服务端未启用应用层加密")
        client_pub_bytes = base64.b64decode(client_pub_b64)
        client_pub = X25519PublicKey.from_public_bytes(client_pub_bytes)
        shared = self._priv.exchange(client_pub)
        return HKDF(
            algorithm=SHA256(),
            length=32,
            salt=None,
            info=E2EE_HKDF_INFO,
        ).derive(shared)

    def unwrap_request(self, payload: Any) -> Tuple[Dict[str, Any], Optional[bytes]]:
        """解包客户端加密信封；若未携带 enc=1 则按明文 JSON 字典兼容返回。"""
        if not isinstance(payload, dict):
            return {}, None
        if payload.get("enc") != 1:
            return payload, None
        client_pub_b64 = str(payload.get("client_pub") or "")
        nonce_b64 = str(payload.get("nonce") or "")
        ct_b64 = str(payload.get("ciphertext") or "")
        if not client_pub_b64 or not nonce_b64 or not ct_b64:
            raise ValueError("加密请求字段不完整")
        if len(ct_b64) > MAX_ENVELOPE_BYTES:
            raise ValueError("加密请求体超出允许大小")
        client_pub_bytes = base64.b64decode(client_pub_b64)
        if len(client_pub_bytes) != 32:
            raise ValueError("客户端公钥长度非法")
        nonce = base64.b64decode(nonce_b64)
        if len(nonce) != 12:
            raise ValueError("加密 Nonce 长度非法")
        ciphertext = base64.b64decode(ct_b64)
        if len(ciphertext) > MAX_ENVELOPE_BYTES:
            raise ValueError("解密前密文超出允许大小")
        session_key = self.derive_session_key(client_pub_b64)
        plaintext = ChaCha20Poly1305(session_key).decrypt(nonce, ciphertext, None)
        inner = json.loads(plaintext.decode("utf-8"))
        if not isinstance(inner, dict):
            raise ValueError("解密后的请求体不是 JSON 对象")
        return inner, session_key

    def wrap_response(self, resp_obj: Dict[str, Any], session_key: Optional[bytes]) -> Dict[str, Any]:
        """当请求为加密信封时，使用同一会话密钥与随机 Nonce 加密响应。"""
        if session_key is None or not HAS_E2EE:
            return resp_obj
        nonce = os.urandom(12)
        plaintext = json.dumps(resp_obj, ensure_ascii=False).encode("utf-8")
        ciphertext = ChaCha20Poly1305(session_key).encrypt(nonce, plaintext, None)
        return {
            "enc": 1,
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
        }
