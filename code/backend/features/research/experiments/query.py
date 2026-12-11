# features/research/experiments/query.py
# SQL queries used by the 'research/experiments' feature.


class ExperimentQuery:

    CREATE_EXP_DETAILS = """
    INSERT INTO ExperimentDetails (experiment_id,
        research_id,
        deliverable_id,
        experiment_title,
        experiment_desc,
        experiment_method,
        created_by)
    VALUES (%s, %s, %s, %s, %s, %s, %s)    
    """

    GET_NEWEST = """
    SELECT * FROM ExperimentDetails
    WHERE experiment_id = LAST_INSERT_ID()
    """

    EDIT_EXP_DETAILS = """
    UPDATE ExperimentDetails 
    SET 
        research_id = %s,
        deliverable_id = %s,
        experiment_title = %s,
        experiment_desc = %s,
        experiment_method = %s,
        created_by = %s
    WHERE experiment_id = %s   
    """

    DELETE_EXP_DETAILS = """
    DELETE FROM ExperimentDetails 
    WHERE experiment_id = %s 
    """

    GET_EXP_DETAILS = """
    SELECT * FROM ExperimentDetails 
    WHERE experiment_id = %s
    """


    DELIVERABLE_CHECK = """
    SELECT *
    FROM Deliverables
    Where deliverable_id = %s
    """

    DELIVERABLE_EXPERIMENTS = """
    SELECT ExperimentDetails.*
    FROM ExperimentDetails JOIN Deliverables ON ExperimentDetails.deliverable_id = Deliverables.deliverable_id 
    Where ExperimentDetails.deliverable_id = %s
    """

    PROJECT_CHECK = """
    SELECT *
    FROM Research
    Where research_id = %s
    """

    
    DELIVERABLE_EXPERIMENTS = """
    SELECT ExperimentDetails.*
    FROM ExperimentDetails 
    JOIN Deliverables ON ExperimentDetails.deliverable_id = Deliverables.deliverable_id
    JOIN Research ON Deliverables.research_id = Research.research_id
    Where Deliverables.deliverable_id = %s
    """

    ADD_RESULT_ENTRY = """
    INSERT INTO ExperimentResults (experiment_id,
    research_idL,
    result_value, 
    metric,
    result_desc)
    VALUES (%s, %s, %s, %s, %s)
    """

    GET_NEWEST_RESULT = """
    SELECT * FROM ExperimentResults
    WHERE experiment_id = LAST_INSERT_ID()
    """

    EDIT_RESULT_ENTRY = """
    UPDATE ExperimentResults
    SET experiment_id = %s,
    research_idL = %s,
    result_value = %s, 
    metric = %s,
    result_desc = %s
    WHERE experiment_id = %s AND `{query}`
    """

    REMOVE_RESULT_ENTRY = """
    DELETE FROM ExperimentResults
    WHERE experiment_id = %s AND `{query}`
    """

    INPUT_WHERE_QUERY = """
    SELECT * FROM ExperimentResults 
    WHERE experiment_id = %s AND `{query}`
    """
    
