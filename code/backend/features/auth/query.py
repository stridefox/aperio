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
        WHERE Users.username = '{username}'
    """

    INVALIDATE_TOKEN = """
    INSERT INTO InvalidatedTokens(token) VALUES 
    ('{token}')
    """

    CHECK_INVALID = """
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM InvalidatedTokens 
                WHERE token = '{token}')
        THEN TRUE 
        ELSE FALSE 
        END AS is_present
    """

    CHECK_ROLE_PERMISSION = """
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM RoleToPermissions 
                WHERE role_id = {role_id} AND permission_id = {permission_id})
        THEN TRUE 
        ELSE FALSE 
        END AS is_present
    """