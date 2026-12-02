"""
/core/security.py

Implements the security utilities for the backend: password hashing
(pwdlib / Argon2) and JWT access token creation and verification (PyJWT).
"""

# Importing from local modules
from core.config import SecuritySettings
from core.exceptions import InvalidToken, TokenExpired
from features.auth.schema.input import UserInformation
from features.auth.schema.response import TokenResponse

# Importing the necessary modules
import jwt
from datetime import datetime, timezone, timedelta
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from uuid import uuid4

class PasswordManager:
    """
    Hashes and verifies user passwords.

    Passwords are hashed, not encrypted: a hash can't be turned back into
    the password. To check a login, the entered password is hashed and
    compared with the stored hash.

    Attributes:
        password_hasher (PasswordHash): pwdlib's recommended hasher (Argon2).
    """
    password_hasher = PasswordHash.recommended()

    def encrypt_password(self, password: str) -> str:
        """
        Hashes a password for storing in the database.

        Args:
            password (str): The plain-text password.

        Returns:
            str: The password hash.
        """
        return self.password_hasher.hash(password)

    def verify_password(self, input_password: str, actual_password: str) -> bool:
        """
        Checks whether a password matches a stored hash.

        Args:
            input_password (str): The plain-text password entered by the user.
            actual_password (str): The password hash stored in the database.

        Returns:
            bool: True if the password matches the hash, otherwise False.
        """
        return self.password_hasher.verify(input_password, actual_password)

class JWTManager:
    """
    Creates and verifies JWT access tokens.

    Attributes:
        jwt_data (SecuritySettings): The secret key, algorithm and expiry
            time, read from the environment.
        oauth2_scheme (OAuth2PasswordBearer): Reads the token from the
            request's "Authorization: Bearer <token>" header.

    Example:
        jwt_manager = JWTManager()
        token = jwt_manager.encode_jwt_token({"sub": user_id})

        @router.get("/me")
        def me(payload: dict = Depends(jwt_manager.decode_jwt_token)): ...
    """
    jwt_data = SecuritySettings()
    oauth2_scheme = OAuth2PasswordBearer(tokenUrl = "/users/login")

    def encode_jwt_token(self, data: UserInformation) -> str:

        # Copying the data 
        data = data.model_copy()

        # Adding the expiry time to the payload
        data["exp"] = (datetime.now(tz=timezone.utc) + 
            timedelta(seconds=self.jwt_data.JWT_EXPIRY_SECONDS))

        # Adding the unique token ID to the payload
        data["jti"] = str(uuid4())

        # Encoding the payload into a JWT token
        token = jwt.encode(
            payload = data, 
            key = self.jwt_data.JWT_SECRET_KEY,
            algorithm = self.jwt_data.JWT_ALGORITHM
        )

        # Formatting token response
        return TokenResponse(
            token_type = "Bearer",
            access_token = token
        )

    def decode_jwt_token(self, token: str = Depends(oauth2_scheme)) -> UserInformation:

        try: 

            # Checking if the token is valid and decoding it
            if 