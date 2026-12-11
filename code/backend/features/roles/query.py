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
        %s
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
        %s
    )
    """

    DELETE_ROLE = """
    DELETE FROM Roles 
        WHERE role_id = %s
    """

    GET_ROLE_BY_TITLE = """
    SELECT * FROM Roles 
        WHERE role_title = %s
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
    SELECT * FROM Permissions 
        WHERE permission_id IN (
            SELECT permission_id FROM RolesToPermissions 
                WHERE role_id = (
                    SELECT role_id FROM Roles 
                        WHERE role_title = %s
                )
        )
    """
