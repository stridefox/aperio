"""
/features/auth/query.py

Provides the queries to be used to query for auth operations.
"""

class AuthQuery: 
    VALIDATE_USER = """
    SELECT 
      Users.username,
      Users.user_type,
      Users.role_id,
      Users.password,
      Users.is_active
    FROM Users 
        WHERE Users.username = %s
    """

    INVALIDATE_TOKEN = """
    INSERT INTO InvalidatedTokens(token) VALUES 
    (%s)
    """

    CHECK_ACTIVE = """
    SELECT is_active FROM Users
        WHERE username = %s
    """

    CHECK_INVALID = """
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM InvalidatedTokens 
                WHERE token = %s)
        THEN TRUE 
        ELSE FALSE 
        END AS is_present
    """

    CHECK_ROLE_PERMISSION = """
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM RolesToPermissions 
                WHERE role_id = %s AND permission_id = %s)
        THEN TRUE 
        ELSE FALSE 
        END AS is_present
    """