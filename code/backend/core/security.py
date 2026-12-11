"""
/core/security.py

Implements the security utilities for the backend: password hashing
(pwdlib / Argon2) and JWT access token creation and verification (PyJWT).
"""

# Importing from local modules
from core.config import SecuritySettings
from core.requesthelper import RequestIDGenerator
from database.query_executor import QueryExecutor
from database.researchinfo.connection import RelationalDatabaseConnection
from features.auth.query import AuthQuery
from features.auth.schema.input import UserInformation
from features.auth.schema.response import TokenResponse
from features.auth.exceptions import InvalidToken, TokenExpired

# Importing the necessary modules
import jwt
from datetime import datetime, timezone, timedelta
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import ValidationError
from pwdlib import PasswordHash
from typing import Annotated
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
    oauth2_scheme = OAuth2PasswordBearer(tokenUrl = "/auth/login")
    db_conn = RelationalDatabaseConnection().db_connection
    req_id = RequestIDGenerator().request_id
    queryagent = QueryExecutor()
    auth_query = AuthQuery()

    def _is_invalidated(self, token: str, db) -> bool:
        # Checked here rather than through AuthService, which imports this module
        result = self.queryagent.execute_query(db, self.auth_query.CHECK_INVALID, (token,))
        return bool(result and result.get("is_present"))

    def _ensure_active(self, user_info: UserInformation, db, request_id: str):
        # A suspended or deleted user's tokens stop working right away, not when they expire
        result = self.queryagent.execute_query(db, self.auth_query.CHECK_ACTIVE, (user_info.user_id,))
        if not (result and result.get("is_active")):
            raise InvalidToken("This account is inactive or no longer exists.", request_id = request_id)

    def encode_jwt_token(self, data: UserInformation) -> TokenResponse:

        # Copying the data 
        data = data.model_dump()

        # Adding the expiry time to the payload
        data["exp"] = (datetime.now(tz=timezone.utc) + 
            timedelta(minutes=self.jwt_data.JWT_EXPIRY_TIME))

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

    def decode_jwt_token(
        self,
        token: Annotated[str, Depends(oauth2_scheme)],
        db: db_conn,
        request_id: req_id,
    ) -> UserInformation:
        try: 

            # Checking if the token is valid and decoding it
            if self._is_invalidated(token, db):
                raise InvalidToken(
                    "The provided token is invalidated.",
                    request_id = request_id
                )

            else:

                # Decoding the token to get the payload
                payload = jwt.decode(
                    jwt = token, 
                    key = self.jwt_data.JWT_SECRET_KEY,
                    algorithms = [self.jwt_data.JWT_ALGORITHM]
                )

                # Validating the payload
                user_info = UserInformation.model_validate(payload)
                self._ensure_active(user_info, db, request_id)
                return user_info

        except jwt.ExpiredSignatureError:
            raise TokenExpired(request_id = request_id)
        except (jwt.InvalidTokenError, ValidationError):
            raise InvalidToken(
                "The provided token is invalid.",
                request_id = request_id
            )

    def renew_jwt_token(
        self,
        token: Annotated[str, Depends(oauth2_scheme)],
        db: db_conn,
        request_id: req_id,
    ) -> TokenResponse:
        

        try: 

            # Checking if the token has been invalidated
            if self._is_invalidated(token, db):
                raise InvalidToken(
                    "The provided token is invalidated.",
                    request_id = request_id
                )

            # Decoding the token to get the payload
            payload = jwt.decode(
                jwt = token, 
                key = self.jwt_data.JWT_SECRET_KEY,
                algorithms = [self.jwt_data.JWT_ALGORITHM],
                options = {"verify_exp": False}
            )

            # Validating the payload
            user_info = UserInformation.model_validate(payload)
            self._ensure_active(user_info, db, request_id)

            # Checking if the token is expired 
            if datetime.now(tz=timezone.utc) >= datetime.fromtimestamp(payload["exp"], tz=timezone.utc):

                # If so, generating a new token with the same payload
                return self.encode_jwt_token(user_info)

            else: 
                # If not, returning the same token
                return TokenResponse(
                    token_type = "Bearer",
                    access_token = token
                )

        except (jwt.InvalidTokenError, ValidationError):
            raise InvalidToken(
                "The provided token is invalid.",
                request_id = request_id
            )