
import hashlib
import hmac

from app.core.config import settings


def verify_pos_pin(pin: str) -> bool:
    salt = settings.POS_PIN_SALT
    stored_hash = settings.POS_PIN_HASH

    if not salt or not stored_hash:
        raise RuntimeError("POS PIN is not configured")

    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode("utf-8"),
        salt.encode("utf-8"),
        600_000
    ).hex()

    return hmac.compare_digest(entered_hash, stored_hash)
