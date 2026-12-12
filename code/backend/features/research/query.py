# features/research/query.py
# SQL queries used by the 'research' feature.

class ResearchQuery:

    CREATEPROJ = """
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

    UPDATEPROJ = """
    UPDATE Research
    SET `{column_name}` = %s
    WHERE research_id = %s
    """

    GETPROJ = """
        SELECT research_id, started_on,  expected_end_time, actual_end_time, is_tentative, description, started_by, project_title, updated_by, updated_at
        FROM Research
        WHERE research_id = %s
    """

    GETALLPROJ = """
    SELECT research_id, started_on, expected_end_time, actual_end_time, is_tentative, description,
           started_by, project_title, updated_by, updated_at
    FROM Research
    ORDER BY research_id;
    """

    DELPROJEXPERIMENTS = """
        DELETE FROM ExperimentDetails
        WHERE research_id = %s
    """

    DELPROJ = """
        DELETE FROM Research
        WHERE research_id = %s
        
    """

    GETLATEST = """
        SELECT * FROM Research WHERE research_id = LAST_INSERT_ID()
        
    """

    CREATEUSERASSIGNMENT = """
    INSERT INTO UserToResearch (research_id, user_id) VALUES (%s, %s)
    """

    DELETEUSERASSIGNMENT = """
    DELETE FROM UserToResearch
    WHERE research_id = %s AND user_id = %s
    """

    GETUSERASSIGNMENT = """
    SELECT 1 FROM UserToResearch
    WHERE research_id = %s AND user_id = %s;
    """

    SHOWASSIGNEDUSERS = """
    SELECT Users.*
    FROM Users
        JOIN UserToResearch ON Users.user_id = UserToResearch.user_id
    WHERE UserToResearch.research_id = %s;
    """

    USEREXIST = """
    SELECT * FROM Users
    WHERE user_id = %s
    """
