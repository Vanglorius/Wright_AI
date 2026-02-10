"""AES-256 encryption for sensitive financial data at rest."""

import base64
import hashlib
import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

from app.core.config import settings


def _get_key() -> bytes:
    """Derive a 32-byte key from the configured encryption key."""
    return hashlib.sha256(settings.ENCRYPTION_KEY.encode()).digest()


def encrypt_value(plaintext: str) -> str:
    """Encrypt a string value using AES-256-CBC. Returns base64-encoded ciphertext."""
    if not plaintext:
        return plaintext

    key = _get_key()
    iv = os.urandom(16)

    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(plaintext.encode()) + padder.finalize()

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_data) + encryptor.finalize()

    return base64.b64encode(iv + ciphertext).decode()


def decrypt_value(encrypted: str) -> str:
    """Decrypt a base64-encoded AES-256-CBC ciphertext."""
    if not encrypted:
        return encrypted

    key = _get_key()
    raw = base64.b64decode(encrypted)

    iv = raw[:16]
    ciphertext = raw[16:]

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded_data = decryptor.update(ciphertext) + decryptor.finalize()

    unpadder = padding.PKCS7(128).unpadder()
    plaintext = unpadder.update(padded_data) + unpadder.finalize()

    return plaintext.decode()
