"""
/features/research/deliverables/query.py

Provides the queries to be implemented for the deliverables feature.
"""

class DeliverableQuery:

    CREATE_DELIVERABLE = """
    INSERT INTO Deliverables (
        research_id,
        original_due,
        completion_date,
        title,
        deliverable_desc,
        completion_status,
        notes,
        created_by
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    UPDATE_DELIVERABLE = """
    UPDATE Deliverables
    SET research_id = %s,
        original_due = %s,
        completion_date = %s,
        title = %s,
        deliverable_desc = %s,
        completion_status = %s,
        notes = %s,
        updated_by = %s
    WHERE deliverable_id = %s
    """

    DELETE_DELIVERABLE = """
    DELETE FROM Deliverables
        WHERE deliverable_id = %s
    """

    GET_LATEST_DELIVERABLE = """
    SELECT * FROM Deliverables
        WHERE deliverable_id = LAST_INSERT_ID()
    """

    GET_DELIVERABLE_BY_ID = """
    SELECT * FROM Deliverables
        WHERE deliverable_id = %s
    """

    GET_DELIVERABLES_BY_RESEARCH = """
    SELECT * FROM Deliverables
        WHERE research_id = %s
    ORDER BY original_due, deliverable_id
    LIMIT %s OFFSET %s
    """

    COUNT_DELIVERABLES_BY_RESEARCH = """
    SELECT COUNT(*) AS total FROM Deliverables
        WHERE research_id = %s
    """

    GET_USER_BY_ID = """
    SELECT user_id FROM Users
        WHERE user_id = %s
    """

    GET_TASK_ASSIGNMENT = """
    SELECT * FROM TaskAssignment
        WHERE deliverable_id = %s AND user_id = %s
    """

    CREATE_TASK_ASSIGNMENT = """
    INSERT INTO TaskAssignment (
        deliverable_id,
        user_id,
        created_by
    ) VALUES (%s, %s, %s)
    """

    DELETE_TASK_ASSIGNMENT = """
    DELETE FROM TaskAssignment
        WHERE deliverable_id = %s AND user_id = %s
    """

    GET_ASSIGNED_USERS = """
    SELECT
        Users.user_id,
        Users.username,
        Users.first_name,
        Users.last_name,
        Users.user_type
    FROM Users
        JOIN TaskAssignment ON Users.user_id = TaskAssignment.user_id
    WHERE TaskAssignment.deliverable_id = %s
    ORDER BY Users.user_id
    LIMIT %s OFFSET %s
    """

    COUNT_ASSIGNED_USERS = """
    SELECT COUNT(*) AS total FROM TaskAssignment
        WHERE deliverable_id = %s
    """
