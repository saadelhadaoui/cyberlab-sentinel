import hashlib
import secrets

import bcrypt

BCRYPT_PREFIXES = ("$2a$", "$2b$", "$2y$")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    if hashed_password.startswith(BCRYPT_PREFIXES):
        return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())

    # Accept hashes created by releases before bcrypt was introduced.
    try:
        parts = hashed_password.split("$")
        if len(parts) != 3 or parts[0] != "sha256":
            return False
        salt = parts[1]
        expected = parts[2]
        actual = hashlib.sha256((plain_password + salt).encode()).hexdigest()
        return secrets.compare_digest(actual, expected)
    except Exception:
        return False
