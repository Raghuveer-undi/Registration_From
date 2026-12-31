import base64
import hashlib
import hmac
import secrets

N, R, P = 16384, 8, 1


def _encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode()


def _scrypt(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=N, r=R, p=P, dklen=64)


def hash_password(password: str) -> str:
    """Hash in the same scrypt format as the maintenance portal's auth.js."""
    salt = secrets.token_bytes(16)
    return f"scrypt${N}${R}${P}${_encode(salt)}${_encode(_scrypt(password, salt))}"


def verify_password(password: str, stored: str) -> bool:
    prefix, salt, key = stored.rsplit("$", 2)
    if prefix != f"scrypt${N}${R}${P}":
        return False
    actual = _encode(_scrypt(password, base64.urlsafe_b64decode(salt + "==")))
    return hmac.compare_digest(actual, key)


def new_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> bytes:
    # Only hashes are stored, so a copy of the database holds no usable tokens.
    return hashlib.sha256(token.encode()).digest()
