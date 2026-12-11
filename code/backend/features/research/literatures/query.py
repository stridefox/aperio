# features/research/literatures/query.py
# SQL queries used by the 'research/literatures' feature.

class LiteratureQuery:
    GETWORKINFO = """
    SELECT
        Literature.doi,
        Literature.title,
        Literature.source, 
        GROUP_CONCAT(CONCAT(Authors.last_name, ", ", Authors.first_name)) as authors,
        Literature.deliverable_id AS latest_relevant_deliverable
    FROM Literature 
        JOIN Attribution ON Attribution.literature_id = Literature.literature_id
        JOIN Authors ON Attribution.author_id = Attribution.author_id
    WHERE Attribution.literature_id = %s
    """

    GETWORKINFOBYAUTHOR = """
    SELECT
        Literature.doi,
        Literature.title,
        Literature.source, 
        GROUP_CONCAT(CONCAT(Authors.last_name, ", ", Authors.first_name)) as authors,
        Literature.deliverable_id AS latest_relevant_deliverable
    FROM Literature 
        JOIN Attribution ON Attribution.literature_id = Literature.literature_id
        JOIN Authors ON Attribution.author_id = Attribution.author_id
    WHERE Authors.last_name = %s AND Authors.first_name = %s
    """

    GETWORKINFOBYPROJ= """
    SELECT
        Literature.doi,
        Literature.title,
        Literature.source, 
        GROUP_CONCAT(CONCAT(Authors.last_name, ", ", Authors.first_name)) as authors,
        Literature.deliverable_id AS latest_relevant_deliverable
    FROM Literature 
    JOIN Attribution ON Attribution.literature_id = Literature.literature_id
    JOIN Authors ON Attribution.author_id = Attribution.author_id
    JOIN Deliverables ON Literature.deliverable_id = Deliverables.deliverable_id
    WHERE Deliverables.research_id = %s 

    """

    GETWORKINFOBYDELIVERABLE= """
    SELECT
        Literature.doi,
        Literature.title,
        Literature.source, 
        GROUP_CONCAT(CONCAT(Authors.last_name, ", ", Authors.first_name)) as authors,
        Literature.deliverable_id AS latest_relevant_deliverable
    FROM Literature 
    JOIN Attribution ON Attribution.literature_id = Literature.literature_id
    JOIN Authors ON Attribution.author_id = Attribution.author_id
    JOIN Deliverables ON Literature.deliverable_id = Deliverables.deliverable_id
    WHERE Deliverables.research_id = %s 

    """

    GETLATESTID = """
    SELECT literature_id FROM Literature
        WHERE literature_id = LAST_INSERT_ID()
    """

    CREATELITENTRY = """
    INSERT INTO Literature
            (doi,
            title,
            source,
            deliverable_id)
    VALUES (%s, %s, %s, %s)
    """

    EDITLITENTRY = """
    UPDATE Literature
    SET 
        doi  = %s
        title  = %s
        source  = %s
        deliverable_id  = %s
    WHERE literature_id = %s
    """

    GETLITENTRY = """
    SELECT * FROM Literature WHERE literature_id = %s
    """

    DELETELITENTRY = """
    DELETE FROM Literature
    WHERE literature_id = %s
    """

    EDITAUTHORENTRY = """
    UPDATE Authors
    SET 
        first_name = %s,
        last_name = %s,
        profession = %s,
        active_since = %s,
        reference = %s
    WHERE author_id = %s
    """

    ATTRIBUTIONEXISTS = """
    SELECT * FROM Attribution WHERE author_id = %s
    """

    ATTRIBUTIONEXISTS2 = """
    SELECT * FROM Attribution WHERE literature_id = %s AND author_id = %s
    """

    DELETEAUTHORENTRY = """
    SELECT * FROM Attribution WHERE author_id = %s
    """

    AUTHOREXISTS = """
    SELECT * FROM Authors WHERE author_id = %s
    """

    AUTHOR_BY_FULLNAME = """
    SELECT * FROM Authors WHERE first_name LIKE %s AND last_name LIKE %s
    """

    AUTHOR_BY_FIRSTNAME = """
    SELECT * FROM Authors WHERE first_name LIKE %s 
    """

    AUTHOR_BY_LASTNAME = """
    SELECT * FROM Authors WHERE last_name LIKE %s
    """
    
    ADDATTRIBUTION = """
    INSERT INTO Attribution (author_id, literature_id) VALUES (%s, %s)
    """

    REMOVEATTRIBUTION = """
    DELETE FROM Attribution WHERE author_id = %s AND literature_id = %s
    """