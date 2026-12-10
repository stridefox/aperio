"""
features/roles/query.py

Implements the SQL queries for the roles feature.
"""

class RolesQuery: 

    INSERT_ROLE = """
    INSERT INTO Roles (
        role_title, 
        role_description, 
        is_critical,
        created_by
    ) VALUES (
        %s, 
        %s, 
        %s,
        (SELECT user_id FROM Users WHERE username = %s)
    )
    """

    INSERT_ROLE_TO_PERM = """
    INSERT INTO RolesToPermissions (
        role_id, 
        permission_id,
        created_by
    ) VALUES (
        %s, 
        %s,
        (SELECT user_id FROM Users WHERE username = %s)
    )
    """

    DELETE_ROLE = """
    DELETE FROM Roles 
        WHERE role_id = %s
    """

    GET_LAST_INSERTED_ROLE = """
    SELECT * FROM Roles 
        WHERE role_id = LAST_INSERT_ID()
    """

    GET_ROLE_BY_ID = """
    SELECT * FROM Roles 
        WHERE role_id = %s
    """

    GET_ALL_ROLES = """
    SELECT * FROM Roles
    ORDER BY role_id
    LIMIT %s OFFSET %s
    """

    GET_ROLE_COUNT = """
    SELECT COUNT(*) AS total_roles FROM Roles
    """

    GET_ROLE_PERMISSIONS = """
    SELECT p.* FROM Permissions p
        JOIN RolesToPermissions rp ON rp.permission_id = p.permission_id
        WHERE rp.role_id = %s
        ORDER BY p.permission_id
    """
