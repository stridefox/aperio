# core/security.py
# Security utilities: password hashing (pwdlib/argon2) and JWT token handling (PyJWT).
# Status: placeholder - not implemented yet.

# Importing from local modules 
from core.config import SecuritySettings

# Importing the necessary modules 
from pwdlib import PasswordHasher

class PasswordManager: 
    password_hasher = PasswordHasher.recommended()

    def encrypt_password(self, password: str):
        return self.password_hasher.hash(password)

    def verify_password(self, input_password: str, actual_password: str):
        return self.password_hasher.verify(input_password, actual_password)

class JWTManager: 
    jwt_data = SecuritySettings()

    def encode_jwt_token(): 
        pass