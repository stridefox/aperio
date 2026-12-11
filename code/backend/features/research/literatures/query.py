# features/research/literatures/query.py
# SQL queries used by the 'research/literatures' feature.

# Each work with its deliverable and a JSON array of its authors; {where} filters the works
WORK_SELECT = """
    SELECT
        Literature.doi,
        Literature.title,
        Literature.source,
        Literature.deliverable_id,
        Deliverables.title AS deliverable_title,
        IF(COUNT(Authors.author_id) = 0, JSON_ARRAY(),
           JSON_ARRAYAGG(JSON_OBJECT(
               'author_id', Authors.author_id,
               'first_name', Authors.first_name,
               'last_name', Authors.last_name,
               'profession', Authors.profession,
               'active_since', Authors.active_since,
               'reference', Authors.reference))) AS authors
    FROM Literature
        JOIN Deliverables ON Deliverables.deliverable_id = Literature.deliverable_id
        LEFT JOIN Attribution ON Attribution.literature_doi = Literature.doi
        LEFT JOIN Authors ON Authors.author_id = Attribution.author_id
    WHERE {where}
    GROUP BY Literature.doi, Deliverables.deliverable_id
    ORDER BY Literature.title, Literature.doi
"""

PAGE = """
    LIMIT %s OFFSET %s
"""

class LiteratureQuery:
    GETWORKINFO = WORK_SELECT.format(where = "Literature.doi = %s")

    GETWORKINFOBYAUTHOR = WORK_SELECT.format(
        where = "Literature.doi IN (SELECT literature_doi FROM Attribution WHERE author_id = %s)") + PAGE

    GETWORKINFOBYPROJ = WORK_SELECT.format(where = "Deliverables.research_id = %s") + PAGE

    GETWORKINFOBYDELIVERABLE = WORK_SELECT.format(where = "Literature.deliverable_id = %s") + PAGE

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
        doi = %s,
        title = %s,
        source = %s,
        deliverable_id = %s
    WHERE doi = %s
    """

    GETLITENTRY = """
    SELECT doi, title, source, deliverable_id FROM Literature WHERE doi = %s
    """

    DELETELITENTRY = """
    DELETE FROM Literature
    WHERE doi = %s
    """

    DELIVERABLEEXISTS = """
    SELECT 1 FROM Deliverables WHERE deliverable_id = %s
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
    SELECT 1 FROM Attribution WHERE literature_doi = %s AND author_id = %s
    """

    DELETEAUTHORENTRY = """
    DELETE FROM Authors WHERE author_id = %s
    """

    AUTHOREXISTS = """
    SELECT author_id, first_name, last_name, profession, active_since, reference
    FROM Authors WHERE author_id = %s
    """

    AUTHOR_BY_FULLNAME = """
    SELECT author_id, first_name, last_name, profession, active_since, reference
    FROM Authors WHERE first_name LIKE %s AND last_name LIKE %s
    ORDER BY last_name, first_name, author_id
    """ + PAGE

    AUTHOR_BY_FIRSTNAME = """
    SELECT author_id, first_name, last_name, profession, active_since, reference
    FROM Authors WHERE first_name LIKE %s
    ORDER BY last_name, first_name, author_id
    """ + PAGE

    AUTHOR_BY_LASTNAME = """
    SELECT author_id, first_name, last_name, profession, active_since, reference
    FROM Authors WHERE last_name LIKE %s
    ORDER BY last_name, first_name, author_id
    """ + PAGE

    HANDLEATTRIBUTION = """
    CALL handle_attribution(%s, %s, %s, %s)
    """

    ADDATTRIBUTION = """
    INSERT INTO Attribution (author_id, literature_doi) VALUES (%s, %s)
    """

    REMOVEATTRIBUTION = """
    DELETE FROM Attribution WHERE author_id = %s AND literature_doi = %s
    """
