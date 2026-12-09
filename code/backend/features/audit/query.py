"""
/features/audit/query.py

Provides the queries to be used for audit operations (QueryLog, DataChangeLog, PIIPolicies).
"""

class AuditQuery:
    QUERY_LOG_FILTERS = """
    WHERE (%s IS NULL OR QueryLog.created_by = %s)
      AND (%s IS NULL OR QueryLog.query_type = %s)
      AND (%s IS NULL OR QueryLog.created_at >= %s)
      AND (%s IS NULL OR QueryLog.created_at <= %s)
    """

    COUNT_QUERY_LOGS = "SELECT COUNT(*) AS total FROM QueryLog" + QUERY_LOG_FILTERS

    LIST_QUERY_LOGS = """
    SELECT
      QueryLog.query_id,
      QueryLog.query_text,
      QueryLog.query_type,
      QueryLog.created_at,
      QueryLog.created_by,
      Users.username AS created_by_username
    FROM QueryLog
        LEFT JOIN Users ON Users.user_id = QueryLog.created_by
    """ + QUERY_LOG_FILTERS + """
    ORDER BY QueryLog.created_at DESC, QueryLog.query_id DESC
    LIMIT %s OFFSET %s
    """

    GET_QUERY_LOG = """
    SELECT
      QueryLog.query_id,
      QueryLog.query_text,
      QueryLog.query_type,
      QueryLog.created_at,
      QueryLog.created_by,
      Users.username AS created_by_username
    FROM QueryLog
        LEFT JOIN Users ON Users.user_id = QueryLog.created_by
        WHERE QueryLog.query_id = %s
    """

    DATA_CHANGE_SELECT = """
    SELECT
      DataChangeLog.query_id,
      DataChangeLog.result_id,
      DataChangeLog.experiment_id,
      DataChangeLog.research_id,
      DataChangeLog.old_data,
      DataChangeLog.updated_data,
      DataChangeLog.relevant_pii,
      PIIPolicies.policy_title AS relevant_pii_title,
      QueryLog.query_type,
      QueryLog.created_at,
      QueryLog.created_by,
      Users.username AS created_by_username
    FROM DataChangeLog
        JOIN QueryLog ON QueryLog.query_id = DataChangeLog.query_id
        LEFT JOIN Users ON Users.user_id = QueryLog.created_by
        LEFT JOIN PIIPolicies ON PIIPolicies.policy_id = DataChangeLog.relevant_pii
    """

    DATA_CHANGE_FILTERS = """
    WHERE (%s IS NULL OR DataChangeLog.query_id = %s)
      AND (%s IS NULL OR DataChangeLog.research_id = %s)
      AND (%s IS NULL OR DataChangeLog.experiment_id = %s)
      AND (%s IS NULL OR DataChangeLog.result_id = %s)
      AND (%s IS NULL OR DataChangeLog.relevant_pii = %s)
    """

    COUNT_DATA_CHANGES = "SELECT COUNT(*) AS total FROM DataChangeLog" + DATA_CHANGE_FILTERS

    LIST_DATA_CHANGES = DATA_CHANGE_SELECT + DATA_CHANGE_FILTERS + """
    ORDER BY QueryLog.created_at DESC, DataChangeLog.query_id DESC
    LIMIT %s OFFSET %s
    """

    LIST_DATA_CHANGES_FOR_QUERY = DATA_CHANGE_SELECT + """
    WHERE DataChangeLog.query_id = %s
    ORDER BY DataChangeLog.research_id, DataChangeLog.experiment_id, DataChangeLog.result_id
    """

    LIST_PII_POLICIES = """
    SELECT * FROM PIIPolicies
    ORDER BY PIIPolicies.policy_id
    """

    GET_PII_POLICY = """
    SELECT * FROM PIIPolicies
        WHERE PIIPolicies.policy_id = %s
    """

    GET_LAST_INSERTED_PII_POLICY = """
    SELECT * FROM PIIPolicies
        WHERE PIIPolicies.policy_id = LAST_INSERT_ID()
    """

    CREATE_PII_POLICY = """
    INSERT INTO PIIPolicies (policy_title, policy_description, function_name, match_pattern, created_by)
    VALUES (%s, %s, %s, %s, (SELECT user_id FROM Users WHERE username = %s))
    """

    UPDATE_PII_POLICY = """
    UPDATE PIIPolicies SET
      policy_title = %s,
      policy_description = %s,
      function_name = %s,
      match_pattern = %s,
      updated_by = (SELECT user_id FROM Users WHERE username = %s)
    WHERE policy_id = %s
    """

    DELETE_PII_POLICY = """
    DELETE FROM PIIPolicies
        WHERE policy_id = %s
    """
