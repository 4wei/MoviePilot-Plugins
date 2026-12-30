import base64
import json
import os
import sys

import pytest

PLUGIN_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../plugins.v3/directresourcesearch")
)
if PLUGIN_DIR not in sys.path:
    sys.path.insert(0, PLUGIN_DIR)

from crypto import E2EEManager, E2EE_HKDF_INFO, HAS_E2EE

pytestmark = pytest.mark.skipif(not HAS_E2EE, reason="cryptography not installed")


def _client_encrypt(server_pub_b64: str, payload: dict):
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    client_priv = X25519PrivateKey.generate()
    client_pub_bytes = client_priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    server_pub = X25519PublicKey.from_public_bytes(base64.b64decode(server_pub_b64))
    shared = client_priv.exchange(server_pub)
    session_key = HKDF(algorithm=SHA256(), length=32, salt=None, info=E2EE_HKDF_INFO).derive(shared)
    nonce = os.urandom(12)
    ct = ChaCha20Poly1305(session_key).encrypt(nonce, json.dumps(payload).encode("utf-8"), None)
    envelope = {
        "enc": 1,
        "client_pub": base64.b64encode(client_pub_bytes).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ct).decode("ascii"),
    }
    return session_key, envelope


def test_e2ee_round_trip():
    mgr = E2EEManager(enabled=True)
    assert mgr.active
    info = mgr.pubkey_info()
    assert info["enabled"] is True
    assert len(info["key_id"]) == 8

    req_payload = {"keyword": "ubuntu", "prefer_chinese": True}
    session_key, envelope = _client_encrypt(info["pubkey"], req_payload)
    decrypted, server_key = mgr.unwrap_request(envelope)
    assert decrypted == req_payload
    assert server_key == session_key

    wrapped = mgr.wrap_response({"success": True, "count": 3}, server_key)
    assert wrapped["enc"] == 1
    from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

    plain = ChaCha20Poly1305(session_key).decrypt(
        base64.b64decode(wrapped["nonce"]),
        base64.b64decode(wrapped["ciphertext"]),
        None,
    )
    assert json.loads(plain.decode("utf-8")) == {"success": True, "count": 3}


def test_e2ee_rejects_tampered_ciphertext():
    mgr = E2EEManager(enabled=True)
    _, envelope = _client_encrypt(mgr.pubkey_info()["pubkey"], {"keyword": "python"})
    raw_ct = bytearray(base64.b64decode(envelope["ciphertext"]))
    raw_ct[0] ^= 0xFF
    envelope["ciphertext"] = base64.b64encode(bytes(raw_ct)).decode("ascii")
    with pytest.raises(Exception):
        mgr.unwrap_request(envelope)


def test_e2ee_rejects_wrong_server_key():
    mgr1 = E2EEManager(enabled=True)
    mgr2 = E2EEManager(enabled=True)
    _, envelope = _client_encrypt(mgr1.pubkey_info()["pubkey"], {"keyword": "libreoffice"})
    with pytest.raises(Exception):
        mgr2.unwrap_request(envelope)


def test_plaintext_passthrough():
    mgr = E2EEManager(enabled=True)
    data, key = mgr.unwrap_request({"keyword": "debian"})
    assert data == {"keyword": "debian"}
    assert key is None
