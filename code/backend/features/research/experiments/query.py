# features/research/experiments/query.py
# SQL queries used by the 'research/experiments' feature.

# Each experiment with its deliverable's title and how many results it has; {where} filters the experiments
EXPERIMENT_SELECT = """
    SELECT
        ExperimentDetails.*,
        Deliverables.title AS deliverable_title,
        (SELECT COUNT(*) FROM ExperimentResults
            WHERE ExperimentResults.experiment_id = ExperimentDetails.experiment_id
              AND ExperimentResults.research_id = ExperimentDetails.research_id) AS result_count
    FROM ExperimentDetails
        JOIN Deliverables ON Deliverables.deliverable_id = ExperimentDetails.deliverable_id
    WHERE {where}
"""

PAGE = """
    LIMIT %s OFFSET %s
"""

RESULT_COLUMNS = "result_id, experiment_id, research_id, result_value, metric, result_desc"

class ExperimentQuery:

    CREATE_EXP_DETAILS = """
    INSERT INTO ExperimentDetails (
        research_id,
        deliverable_id,
        experiment_title,
        experiment_desc,
        experiment_method,
        created_by)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    GET_NEWEST_ID = """
    SELECT LAST_INSERT_ID() AS experiment_id
    """

    EDIT_EXP_DETAILS = """
    UPDATE ExperimentDetails
    SET
        deliverable_id = %s,
        experiment_title = %s,
        experiment_desc = %s,
        experiment_method = %s
    WHERE experiment_id = %s
    """

    DELETE_EXP_DETAILS = """
    DELETE FROM ExperimentDetails
    WHERE experiment_id = %s
    """

    GET_EXP_DETAILS = EXPERIMENT_SELECT.format(where = "ExperimentDetails.experiment_id = %s")

    DELIVERABLE_EXPERIMENTS = EXPERIMENT_SELECT.format(where = "ExperimentDetails.deliverable_id = %s") + """
    ORDER BY ExperimentDetails.experiment_id
    """ + PAGE

    PROJECT_EXPERIMENTS = EXPERIMENT_SELECT.format(where = "ExperimentDetails.research_id = %s") + """
    ORDER BY ExperimentDetails.experiment_id
    """ + PAGE

    DELIVERABLE_CHECK = """
    SELECT deliverable_id, research_id
    FROM Deliverables
    WHERE deliverable_id = %s
    """

    PROJECT_CHECK = """
    SELECT 1
    FROM Research
    WHERE research_id = %s
    """

    ADD_RESULT_ENTRY = """
    INSERT INTO ExperimentResults (experiment_id,
        research_id,
        result_value,
        metric,
        result_desc)
    VALUES (%s, %s, %s, %s, %s)
    """

    GET_RESULT = "SELECT " + RESULT_COLUMNS + """
    FROM ExperimentResults
    WHERE result_id = %s
    """

    GET_NEWEST_RESULT = "SELECT " + RESULT_COLUMNS + """
    FROM ExperimentResults
    WHERE result_id = LAST_INSERT_ID()
    """

    EDIT_RESULT_ENTRY = """
    UPDATE ExperimentResults
    SET result_value = %s,
        metric = %s,
        result_desc = %s
    WHERE result_id = %s
    """

    REMOVE_RESULT_ENTRY = """
    DELETE FROM ExperimentResults
    WHERE result_id = %s
    """

    LIST_RESULTS = "SELECT " + RESULT_COLUMNS + """
    FROM ExperimentResults
    WHERE experiment_id = %s
    ORDER BY result_id
    """ + PAGE
