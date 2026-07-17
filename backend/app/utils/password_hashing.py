import hashlib
import secrets

# Simple SHA256-based password hashing for testing
# In production, use bcrypt or argon2 via passlib

def hash_password(password: str) -> str:
    """Hash a password using SHA256 with a random salt."""
    salt = secrets.token_hex(16)
    hash_val = hashlib.sha256((password + salt).encode()).hexdigest()
    return f"sha256${salt}${hash_val}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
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
