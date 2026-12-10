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
    WHERE research_id = %s; 
    """


    GETPROJ = """
        SELECT research_id, started_on,  expected_end_time, actual_end_time, is_tentative, description, started_by, project_title, updated_by, updated_at
        FROM Research
        WHERE research_id = %s;
    """


    DELPROJ = """
        DELETE FROM Research
        WHERE research_id = %s;
        
    """

    GETLATEST = """
        SELECT * FROM Research WHERE research_id = LAST_INSERT_ID();
        
    """
