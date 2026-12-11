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

    EDIT_EXP_DETAILS = """
    UPDATE ExperimentDetails 
    SET experiment_id = %s,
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
    WHERE experiment_id = %s AND research_id = %s
    """

    GET_EXP_DETAILS = """
    SELECT * FROM ExperimentDetails 
    WHERE experiment_id = %s
    """

    ADD_RESULT_ENTRY = """
    INSERT INTO ExperimentResults (experiment_id,
    research_idL,
    result_value, 
    metric,
    result_desc)
    VALUES (%s, %s, %s, %s, %s)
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

    USER_WHERE_QUERY = """
    SELECT * FROM ExperimentResults 
    WHERE experiment_id = %s AND `{query}`
    """
    
