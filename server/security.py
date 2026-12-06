import base64
import hashlib
import hmac
import json
import secrets
import struct
import time
from urllib.parse import quote
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat


def digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def secret() -> str:
    return secrets.token_urlsafe(32)


_ARGON2 = PasswordHasher(type=Type.ID)


def password_hash(password: str) -> str:
    if len(password) < 10 or len(password) > 1024:
        raise ValueError("Password must contain 10–1024 characters")
    return _ARGON2.hash(password)


def password_verify(password: str, encoded: str) -> bool:
    if not isinstance(password, str) or not isinstance(encoded, str):
        return False
    if encoded.startswith("$argon2id$"):
        try:
            return _ARGON2.verify(encoded, password)
        except (VerifyMismatchError, InvalidHashError, VerificationError, TypeError, ValueError):
            return False
    if encoded.startswith("scrypt$"):
        try:
            _, n, r, p, salt, expected = encoded.split("$")
            actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p), dklen=32)
            return hmac.compare_digest(actual.hex(), expected)
        except (ValueError, TypeError):
            return False
    return False


def password_needs_rehash(encoded: str) -> bool:
    if not isinstance(encoded, str) or not encoded.startswith("$argon2id$"):
        return True
    try:
        return _ARGON2.check_needs_rehash(encoded)
    except (InvalidHashError, TypeError, ValueError):
        return True


def canonical(payload: dict) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def totp_secret() -> str:
    """Return a 160-bit Base32 TOTP secret without padding."""
    return base64.b32encode(secrets.token_bytes(20)).decode("ascii").rstrip("=")


def totp_at(secret_b32: str, step: int, digits: int = 6) -> str:
    """Compute an RFC 6238 HMAC-SHA1 OTP for a 30-second counter step."""
    padded = secret_b32.upper() + "=" * (-len(secret_b32) % 8)
    key = base64.b32decode(padded, casefold=True)
    digest_bytes = hmac.new(key, struct.pack(">Q", step), hashlib.sha1).digest()
    offset = digest_bytes[-1] & 0x0F
    code_int = (struct.unpack(">I", digest_bytes[offset:offset + 4])[0] & 0x7FFFFFFF) % (10 ** digits)
    return f"{code_int:0{digits}d}"


def totp_verify(secret_b32: str, code: str, *, now_ts: int | None = None, last_step: int = 0, window: int = 1) -> int | None:
    """Verify a 6-digit TOTP code with +-1 step drift and replay rejection."""
    if not code or len(code) != 6 or not code.isdigit():
        return None
    current_step = int((time.time() if now_ts is None else now_ts) // 30)
    for step in range(current_step - window, current_step + window + 1):
        if step <= last_step:
            continue
        if hmac.compare_digest(totp_at(secret_b32, step), code):
            return step
    return None


def totp_uri(secret_b32: str, username: str, issuer: str = "KidSafe") -> str:
    """Build a standard otpauth:// URI for authenticator apps."""
    label = quote(f"{issuer}:{username}")
    return f"otpauth://totp/{label}?secret={secret_b32}&issuer={quote(issuer)}&algorithm=SHA1&digits=6&period=30"


class Crypto:
    def __init__(self, key: bytes, seed: bytes):
        self.aes = AESGCM(key)
        self.signer = Ed25519PrivateKey.from_private_bytes(seed)

    def encrypt(self, value: str) -> str:
        nonce = secrets.token_bytes(12)
        return base64.b64encode(nonce + self.aes.encrypt(nonce, value.encode(), b"kidsafe:v1")).decode()

    def decrypt(self, value: str) -> str:
        raw = base64.b64decode(value)
        return self.aes.decrypt(raw[:12], raw[12:], b"kidsafe:v1").decode()

    def envelope(self, payload: dict) -> dict:
        return {"payload": payload, "signature": base64.b64encode(self.signer.sign(canonical(payload))).decode(),
                "public_key": base64.b64encode(self.signer.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)).decode()}
