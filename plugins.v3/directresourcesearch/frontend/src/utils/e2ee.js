import { x25519 } from '@noble/curves/ed25519.js'
import { chacha20poly1305 } from '@noble/ciphers/chacha.js'
import { hkdf } from '@noble/hashes/hkdf.js'
import { sha256 } from '@noble/hashes/sha2.js'

const HKDF_INFO = new TextEncoder().encode('drs-e2ee-v1')

function b64ToBytes(b64) {
  const bin = atob(b64)
  const out = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i)
  return out
}

function bytesToB64(bytes) {
  let bin = ''
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i])
  return btoa(bin)
}

function randomBytes(len) {
  const out = new Uint8Array(len)
  if (typeof globalThis.crypto !== 'undefined' && typeof globalThis.crypto.getRandomValues === 'function') {
    globalThis.crypto.getRandomValues(out)
  } else {
    for (let i = 0; i < len; i++) out[i] = Math.floor(Math.random() * 256)
  }
  return out
}

function randomX25519PrivateKey() {
  if (typeof x25519.utils.randomSecretKey === 'function') {
    return x25519.utils.randomSecretKey()
  }
  return x25519.utils.randomPrivateKey()
}

/**
 * 使用 X25519 临时密钥协商 + HKDF-SHA256 + ChaCha20-Poly1305 加密请求体。
 * 纯 JS 实现，支持内网纯 HTTP（不依赖浏览器的 crypto.subtle）。
 */
export function encryptEnvelope(serverPubB64, payloadObj) {
  const serverPub = b64ToBytes(serverPubB64)
  const clientPriv = randomX25519PrivateKey()
  const clientPub = x25519.getPublicKey(clientPriv)
  const sharedSecret = x25519.getSharedSecret(clientPriv, serverPub)
  const sessionKey = hkdf(sha256, sharedSecret, new Uint8Array(0), HKDF_INFO, 32)
  const nonce = randomBytes(12)
  const plaintext = new TextEncoder().encode(JSON.stringify(payloadObj))
  const ciphertext = chacha20poly1305(sessionKey, nonce).encrypt(plaintext)
  return {
    sessionKey,
    envelope: {
      enc: 1,
      client_pub: bytesToB64(clientPub),
      nonce: bytesToB64(nonce),
      ciphertext: bytesToB64(ciphertext),
    },
  }
}

/**
 * 解密服务端返回的 ChaCha20-Poly1305 密文响应。
 */
export function decryptEnvelope(sessionKey, resp) {
  if (!resp || resp.enc !== 1) return resp
  const nonce = b64ToBytes(resp.nonce)
  const ciphertext = b64ToBytes(resp.ciphertext)
  const plaintext = chacha20poly1305(sessionKey, nonce).decrypt(ciphertext)
  return JSON.parse(new TextDecoder().decode(plaintext))
}
