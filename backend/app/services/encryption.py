import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

class EncryptionService:
    @staticmethod
    def generate_key() -> bytes:
        return AESGCM.generate_key(bit_length=256)

    @staticmethod
    def encrypt_data(data: bytes, key: bytes) -> tuple[bytes, bytes, bytes]:
        """
        Encrypts data using AES-GCM.
        Returns (encrypted_data, nonce, tag).
        Note: cryptography's AESGCM.encrypt returns ciphertext + tag appended.
        """
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)
        # AESGCM in cryptography handles the tag automatically (appends it to ciphertext)
        ciphertext_with_tag = aesgcm.encrypt(nonce, data, None)
        
        # We'll split them for explicit storage as requested in schema
        # Tag is the last 16 bytes
        tag = ciphertext_with_tag[-16:]
        ciphertext = ciphertext_with_tag[:-16]
        
        return ciphertext, nonce, tag

    @staticmethod
    def decrypt_data(ciphertext: bytes, key: bytes, nonce: bytes, tag: bytes) -> bytes:
        aesgcm = AESGCM(key)
        # Re-append tag for cryptography's AESGCM
        return aesgcm.decrypt(nonce, ciphertext + tag, None)

encryption_service = EncryptionService()
