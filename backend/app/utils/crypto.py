from cryptography.fernet import Fernet
import base64
import hashlib

class CryptoUtil:
    def __init__(self, key):
        key_bytes = key.encode('utf-8')
        key_bytes = hashlib.sha256(key_bytes).digest()
        key_bytes = base64.urlsafe_b64encode(key_bytes)
        self.cipher = Fernet(key_bytes)
    
    def encrypt(self, text):
        if not text:
            return ''
        return self.cipher.encrypt(text.encode('utf-8')).decode('utf-8')
    
    def decrypt(self, encrypted_text):
        if not encrypted_text:
            return ''
        return self.cipher.decrypt(encrypted_text.encode('utf-8')).decode('utf-8')
