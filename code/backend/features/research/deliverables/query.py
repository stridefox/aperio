# features/research/deliverables/query.py
# SQL queries used by the 'deliverables' sub-feature (Deliverables & TaskAssignment).

class DeliverableQuery:

    CREATEDELIVERABLE = """
    INSERT INTO Deliverables
            (research_id,
            original_due,
            started_on,
            completion_date,
            title,
            deliverable_desc,
            completion_status,
            notes)
    VALUES (%s, %s, COALESCE(%s, CURRENT_TIMESTAMP), %s, %s, %s, %s, %s);
    """

    UPDATEDELIVERABLE = """
    UPDATE Deliverables
    SET `{column_name}` = %s
    WHERE deliverable_id = %s;
    """

    DELETEDELIVERABLE = """
    DELETE FROM Deliverables
    WHERE deliverable_id = %s;
    """

    GETDELIVERABLE = """
    SELECT * FROM Deliverables
    WHERE deliverable_id = %s;
    """

    GETLATEST = """
    SELECT * FROM Deliverables
    WHERE deliverable_id = LAST_INSERT_ID();
    """

    SHOWMATCHEDDELIVERABLES = """
    SELECT * FROM Deliverables
    WHERE research_id = %s
    ORDER BY original_due;
    """

    USEREXIST = """
    SELECT 1 FROM Users
    WHERE user_id = %s;
    """

    CREATETASKASSIGNMENT = """
    INSERT INTO TaskAssignment (deliverable_id, user_id) VALUES (%s, %s);
    """

    DELETETASKASSIGNMENT = """
    DELETE FROM TaskAssignment
    WHERE deliverable_id = %s AND user_id = %s;
    """

    GETTASKASSIGNMENT = """
    SELECT 1 FROM TaskAssignment
    WHERE deliverable_id = %s AND user_id = %s;
    """

    SHOWASSIGNEDUSERS = """
    SELECT Users.*
    FROM Users
        JOIN TaskAssignment ON Users.user_id = TaskAssignment.user_id
    WHERE TaskAssignment.deliverable_id = %s;
    """
