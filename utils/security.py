import hashlib
import hmac
import os

ITERATIONS = 200_000


def hash_password(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return salt.hex() + "$" + digest.hex()


def verify_password(password, stored):
    salt_hex, digest_hex = stored.split("$")
    salt = bytes.fromhex(salt_hex)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return hmac.compare_digest(digest.hex(), digest_hex)


if __name__ == "__main__":
    stored = hash_password("admin123")
    print("Stored value:", stored)
    print("Right password:", verify_password("admin123", stored))
    print("Wrong password:", verify_password("wrong", stored))