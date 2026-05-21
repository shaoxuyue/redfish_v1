import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'redfish-management-secret-key-2024'
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'data', 'redfish.db')
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY') or 'this-is-a-32-byte-encryption-key!'
