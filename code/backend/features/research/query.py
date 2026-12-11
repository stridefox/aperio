# features/research/query.py
# SQL queries used by the 'research' feature.

class ResearchQuery:

    CREATE_PROJ = """
    INSERT INTO Research
            (started_on,
            expected_end_time,
            actual_end_time,
            is_tentative,
            started_by,
            project_title,
            description)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    UPDATE_PROJ = """
    UPDATE Research
<<<<<<< HEAD
    SET 
        started_on = %s,
        expected_end_time = %s,
        actual_end_time = %s,
        is_tentative = %s,
        started_by = %s,
        project_title = %s,
        description = %s
=======
    SET `{column_name}` = %s
>>>>>>> origin/main
    WHERE research_id = %s
    """


    GET_PROJ = """
        SELECT research_id, started_on, expected_end_time, actual_end_time, is_tentative, description, started_by, project_title, updated_by, updated_at
        FROM Research
        WHERE research_id = %s
    """


    DEL_PROJ = """
        DELETE FROM Research
        WHERE research_id = %s
<<<<<<< HEAD
    """

    GET_LATEST = """
        SELECT * FROM Research WHERE research_id = LAST_INSERT_ID()
    """

    CREATE_USER_ASSIGNMENT = """
=======
        
    """

    GETLATEST = """
        SELECT * FROM Research WHERE research_id = LAST_INSERT_ID()
        
    """

    CREATEUSERASSIGNMENT = """
>>>>>>> origin/main
    INSERT INTO UserToResearch (research_id, user_id) VALUES (%s, %s)
    """

    DELETE_USER_ASSIGNMENT = """
    DELETE FROM UserToResearch
    WHERE research_id = %s AND user_id = %s
    """


    SHOW_ASSIGNED_USERS = """
    SELECT Users.* 
    FROM Users 
        JOIN UserToResearch ON Users.user_id = UserToResearch.user_id
        JOIN Research ON UserToResearch.research_id = Research.research_id
    WHERE Research.research_id = %s
    """

    USER_EXIST = """
    SELECT * FROM Users
    WHERE user_id = %s
    """

    ASSIGNMENT_EXISTS = """
        SELECT * FROM Users
        WHERE user_id = %s AND research_id = %s
    """
