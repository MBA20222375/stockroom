import hashlib
import hmac
import os
import time
from base64 import urlsafe_b64encode

SECRET = os.getenv("SECRET_KEY", "dev-secret-change-me")
TOKEN_TTL_SECONDS = 60 * 60 * 8


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, _ = stored.split("$", 1)
    except ValueError:
        return False
    return hmac.compare_digest(hash_password(password, salt), stored)


def create_token(email: str) -> str:
    issued = int(time.time())
    payload = f"{email}|{issued}"
    signature = hmac.new(SECRET.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return urlsafe_b64encode(f"{payload}|{signature}".encode()).decode()


def read_token(token: str) -> str | None:
    try:
        decoded = __import__("base64").urlsafe_b64decode(token.encode()).decode()
        email, issued, signature = decoded.rsplit("|", 2)
    except Exception:
        return None
    expected = hmac.new(SECRET.encode(), f"{email}|{issued}".encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        return None
    if int(time.time()) - int(issued) > TOKEN_TTL_SECONDS:
        return None
    return email
