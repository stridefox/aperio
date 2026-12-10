"""
/features/permissions/query.py
SQL queries used by the 'permissions' feature.
"""

class PermissionsQuery:
    """
    Class to hold SQL queries for the permissions feature
    """
    VIEW_ALL_PERMISSIONS = """
    SELECT * FROM Permissions
    ORDER BY permission_id
    LIMIT %s OFFSET %s
    """

    CHECK_AVAILABLE_PERMISSIONS = """
    SELECT COUNT(*) AS total_permissions FROM Permissions
    """

