"""
/core/security.py

Implements the security utilities for the backend: password hashing
(pwdlib / Argon2) and JWT access token creation and verification (PyJWT).
"""

# Importing from local modules
from core.config import SecuritySettings
from core.exceptions import InvalidToken, TokenExpired

# Importing the necessary modules
import jwt
from datetime import datetime, timezone, timedelta
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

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

    def encode_jwt_token(self, data: dict) -> str:
        """
        Creates a signed access token.

        Args:
            data (dict): The claims to put in the token, e.g. {"sub": user_id}.
                An "exp" (expiry) claim is added automatically.

        Returns:
            str: The encoded JWT.
        """

        # Creating a copy without modifying data
        data = data.copy()

        # PyJWT rejects tokens whose "sub" isn't a string when decoding, so
        # convert it here (e.g. an integer user ID)
        if "sub" in data:
            data["sub"] = str(data["sub"])

        # Adding the expiry information
        data['exp'] = datetime.now(timezone.utc) + timedelta(minutes = self.jwt_data.JWT_EXPIRY_TIME)

        # Generating the token
        token = jwt.encode(
            payload = data,
            key = self.jwt_data.JWT_SECRET_KEY,
            algorithm = self.jwt_data.JWT_ALGORITHM
        )

        # Returning the token
        return token

    def decode_jwt_token(self, token: str = Depends(oauth2_scheme)) -> dict:
        """
        Verifies an access token and returns its claims. Use it as a FastAPI
        dependency to protect a route.

        Args:
            token (str): The JWT, read from the Authorization header by
                oauth2_scheme.

        Returns:
            dict: The token's claims, e.g. {"sub": "7", "exp": 1764300000}.

        Raises:
            TokenExpired: If the token's expiry time has passed.
            InvalidToken: If the token is malformed or its signature is invalid.
        """

        try:

            # Decoding the token; this also checks the signature and expiry
            data = jwt.decode(
                token,
                key = self.jwt_data.JWT_SECRET_KEY,
                algorithms = [self.jwt_data.JWT_ALGORITHM]
            )

        except jwt.ExpiredSignatureError:

            # Raising exception for an expired token. Must come before
            # PyJWTError, which it is a subclass of
            raise TokenExpired()

        except jwt.PyJWTError:

            # Raising exception for any other invalid token
            raise InvalidToken()

        # Returning the token's claims
        return data
