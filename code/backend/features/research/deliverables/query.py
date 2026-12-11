# features/research/deliverables/query.py
# SQL queries used by the 'deliverables' sub-feature (Deliverables & TaskAssignment).
# Status: placeholder - not implemented yet.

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
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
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

    #like the column input, allows use for single and list
    READDELIVERABLEBYID = """
    SELECT
    FROM Deliverables
    WHERE `{search_key}` = %s;
    """
    USEREXIST = """
    SELECT * FROM User
    WHERE user_id = %s;
    """
    CREATETASKASSIGNMENT = """
    INSERT INTO TaskAssignment (deliverable_id, user_id) VALUES (%s, %s);
    """

    DELETETASKASSIGNMENT = """
    DELETE FROM TaskAssignment
    WHERE deliverable_id = %s AND user_id = %s;
    """

    SHOWASSIGNEDUSERS = """
    SELECT * 
    FROM Users 
        JOIN TaskAssignment ON User.user_id = TaskAssignment.user_id
        JOIN Deliverables ON TaskAssignment.deliverable_id = Deliverables.deliverable_id
    WHERE Deliverable.deliverable_id = %s 
    """
    SHOWMATCHEDDELIVERABLES = """
    SELECT * 
    FROM Deliverables ON TaskAssignment.deliverable_id = Deliverables.deliverable_id
    WHERE Deliverable.research_id = %s 
    """
    
    GETLATEST = """
        SELECT * FROM Deliverables WHERE deliverable_id = LAST_INSERT_ID();
        
    """
