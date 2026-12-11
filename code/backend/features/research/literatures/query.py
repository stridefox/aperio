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

    CREATELITENTRY = """
    INSERT INTO Literature
            (doi,
            title,
            source,
            deliverable_id)
    VALUES (%s, %s, %s, %s);
    """

    EDITLITENTRY = """
    UPDATE Literature
    SET 
        doi  = %s
        title  = %s
        source  = %s
        deliverable_id  = %s
    WHERE literature_id = %s; 
    """

    DELETELITENTRY = """
        DELETE FROM Literature
        WHERE literature_id = %s;
    """

    EDITAUTHORENTRY = """
    UPDATE Authors
    SET 
    first_name = %s,
    last_name = %s,
    profession = %s,
    active_since = %s,
    reference = %s
    WHERE author_id = %s; 
    """

    ATTRIBUTIONEXISTS = """
    SELECT * FROM Attribution WHERE author_id = %s;
    """

    DELETEAUTHORENTRY = """
    SELECT * FROM Attribution WHERE author_id = %s;
    """

    LISTLITBYPROJECT = """
    SELECT Literature.*
    FROM Literature JOIN Deliverables ON Literature.deliverable_id = Deliverables.deliverable_id
    WHERE Deliverables.research_id = %s;
    """

    LISTLITBYDELIVERABLE = """
    SELECT Literature.*
    FROM Literature JOIN Deliverables ON Literature.deliverable_id = Deliverables.deliverable_id
    WHERE Deliverables.deliverable_id = %s;
    """
    
    LISTLITBYAUTHORACROSSDB = """
    SELECT Literature.*
    FROM Literature JOIN Attribution ON Literature.literature_id = Attribution.literature_id
    WHERE Attribution.author_id = %s;
    """

