
import getpass
import hashlib
import secrets

salt = secrets.token_hex(16)

pin = getpass.getpass("Enter your POS security PIN: ")

if not pin.isdigit() or len(pin) < 4:
    raise ValueError("PIN must contain at least 4 digits")

pin_hash = hashlib.pbkdf2_hmac(
    "sha256",
    pin.encode("utf-8"),
    salt.encode("utf-8"),
    600_000
).hex()

print("\nAdd these values to your backend/.env file:\n")
print(f"POS_PIN_SALT={salt}")
print(f"POS_PIN_HASH={pin_hash}")
