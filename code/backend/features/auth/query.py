"""
/features/auth/query.py

Provides the queries to be used to query for auth operations.
"""

# Importing the necessary modules


class AuthQuery: 
    VALIDATE_USER = """
    SELECT * FROM Users 
        WHERE Users.username = %(username)s
    """

    INVALIDATE_TOKEN = """
    INSERT INTO InvalidatedTokens(token) VALUES 
    (%(token)s)
    """

    CHECK_INVALID = """
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM InvalidatedTokens 
                WHERE token = %(input_token)s)
        THEN TRUE 
        ELSE FALSE 
        END AS is_present
    """