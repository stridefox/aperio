"""
features/users/query.py

SQL queries used by the 'users' feature.
"""

class UserQuery:
    """
    Class containing SQL queries for user operations.
    """
    INSERT_USER = """
        INSERT INTO Users (
            username,
            password, 
            email,
            first_name, 
            last_name,
            user_type, 
            is_active, 
            role_id, 
            supervisor_id, 
            created_by
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        """

    UPDATE_USER_PASSWORD = """
        UPDATE Users
        SET password = %s, updated_by = %s
        WHERE user_id = %s;
        """
    
    SUSPEND_USER = """
        UPDATE Users
        SET is_active = FALSE, updated_by = %s
        WHERE user_id = %s;
        """

    DELETE_USER = """
        DELETE FROM Users
        WHERE user_id = %s;
        """

    VIEW_SINGLE_USER = """
        SELECT * FROM Users 
            WHERE user_id = %s;
        """

    VIEW_LAST_INSERTED_USER = """
        SELECT * FROM Users
            WHERE user_id = LAST_INSERT_ID();
        """

    VIEW_USER_BY_USERNAME = """
        SELECT * FROM Users
            WHERE username = %s;
        """

    VIEW_ALL_USERS = """
        SELECT * FROM Users 
            LIMIT %s OFFSET %s;
        """

    CHECK_NEXT_AVAILABLE_URL = """
        SELECT COUNT(*) AS total_users FROM Users;
        """
