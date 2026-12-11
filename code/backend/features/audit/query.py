"""
/features/audit/query.py

Provides the queries to be used for audit operations (QueryLog, DataChangeLog, PIIPolicies).
List queries take a {where} clause built by AuditQuery.where() from the filters that were set.
"""

DATA_CHANGE_KEY = ("DataChangeLog.query_id", "DataChangeLog.result_id",
                   "DataChangeLog.experiment_id", "DataChangeLog.research_id")

# JSON_ARRAYAGG over a LEFT JOIN yields [{"policy_id": null, ...}] for a row with no policies,
# so rows without a match get an empty JSON array instead
PII_POLICIES_AGG = """
      IF(COUNT(PIIPolicies.policy_id) = 0,
         JSON_ARRAY(),
         JSON_ARRAYAGG(JSON_OBJECT('policy_id', PIIPolicies.policy_id,
                                   'policy_title', PIIPolicies.policy_title))) AS pii_policies
"""

class AuditQuery:
    QUERY_LOG_CONDITIONS = {
        "created_by": "QueryLog.created_by = %s",
        "query_type": "QueryLog.query_type = %s",
        "start_date": "QueryLog.created_at >= %s",
        "end_date": "QueryLog.created_at <= %s",
        "pii_policy_id": """EXISTS (
          SELECT 1 FROM QueryLogPIIPolicies
              WHERE QueryLogPIIPolicies.query_id = QueryLog.query_id
                AND QueryLogPIIPolicies.policy_id = %s)""",
    }

    DATA_CHANGE_CONDITIONS = {
        "query_id": "DataChangeLog.query_id = %s",
        "research_id": "DataChangeLog.research_id = %s",
        "experiment_id": "DataChangeLog.experiment_id = %s",
        "result_id": "DataChangeLog.result_id = %s",
        "pii_policy_id": """EXISTS (
          SELECT 1 FROM DataChangePIIPolicies
              WHERE DataChangePIIPolicies.query_id = DataChangeLog.query_id
                AND DataChangePIIPolicies.result_id = DataChangeLog.result_id
                AND DataChangePIIPolicies.experiment_id = DataChangeLog.experiment_id
                AND DataChangePIIPolicies.research_id = DataChangeLog.research_id
                AND DataChangePIIPolicies.policy_id = %s)""",
    }

    @staticmethod
    def where(conditions: dict[str, str], values: dict) -> tuple[str, tuple]:
        used = [name for name in conditions if values.get(name) is not None]
        if not used:
            return "", ()
        clause = "WHERE " + "\n  AND ".join(conditions[name] for name in used)
        return clause, tuple(values[name] for name in used)

    QUERY_LOG_SELECT = """
    SELECT
      QueryLog.query_id,
      QueryLog.query_text,
      QueryLog.query_type,
      QueryLog.created_at,
      QueryLog.created_by,
      Users.username AS created_by_username,
    """ + PII_POLICIES_AGG + """
    FROM QueryLog
        LEFT JOIN Users ON Users.user_id = QueryLog.created_by
        LEFT JOIN QueryLogPIIPolicies ON QueryLogPIIPolicies.query_id = QueryLog.query_id
        LEFT JOIN PIIPolicies ON PIIPolicies.policy_id = QueryLogPIIPolicies.policy_id
    """

    QUERY_LOG_GROUP = """
    GROUP BY QueryLog.query_id, Users.user_id
    """

    COUNT_QUERY_LOGS = """
    SELECT COUNT(*) AS total FROM QueryLog
    {where}
    """

    LIST_QUERY_LOGS = QUERY_LOG_SELECT + """
    {where}
    """ + QUERY_LOG_GROUP + """
    ORDER BY QueryLog.created_at DESC, QueryLog.query_id DESC
    LIMIT %s OFFSET %s
    """

    GET_QUERY_LOG = QUERY_LOG_SELECT + """
    WHERE QueryLog.query_id = %s
    """ + QUERY_LOG_GROUP

    DATA_CHANGE_SELECT = """
    SELECT
      DataChangeLog.query_id,
      DataChangeLog.result_id,
      DataChangeLog.experiment_id,
      DataChangeLog.research_id,
      DataChangeLog.old_data,
      DataChangeLog.updated_data,
      QueryLog.query_type,
      QueryLog.created_at,
      QueryLog.created_by,
      Users.username AS created_by_username,
    """ + PII_POLICIES_AGG + """
    FROM DataChangeLog
        JOIN QueryLog ON QueryLog.query_id = DataChangeLog.query_id
        LEFT JOIN Users ON Users.user_id = QueryLog.created_by
        LEFT JOIN DataChangePIIPolicies
            ON DataChangePIIPolicies.query_id = DataChangeLog.query_id
           AND DataChangePIIPolicies.result_id = DataChangeLog.result_id
           AND DataChangePIIPolicies.experiment_id = DataChangeLog.experiment_id
           AND DataChangePIIPolicies.research_id = DataChangeLog.research_id
        LEFT JOIN PIIPolicies ON PIIPolicies.policy_id = DataChangePIIPolicies.policy_id
    """

    DATA_CHANGE_GROUP = """
    GROUP BY """ + ", ".join(DATA_CHANGE_KEY) + """, QueryLog.query_id, Users.user_id
    """

    COUNT_DATA_CHANGES = """
    SELECT COUNT(*) AS total FROM DataChangeLog
    {where}
    """

    LIST_DATA_CHANGES = DATA_CHANGE_SELECT + """
    {where}
    """ + DATA_CHANGE_GROUP + """
    ORDER BY QueryLog.created_at DESC, DataChangeLog.query_id DESC
    LIMIT %s OFFSET %s
    """

    LIST_DATA_CHANGES_FOR_QUERY = DATA_CHANGE_SELECT + """
    WHERE DataChangeLog.query_id = %s
    """ + DATA_CHANGE_GROUP + """
    ORDER BY DataChangeLog.research_id, DataChangeLog.experiment_id, DataChangeLog.result_id
    """

    COUNT_PII_POLICIES = """
    SELECT COUNT(*) AS total FROM PIIPolicies
    """

    LIST_PII_POLICIES = """
    SELECT * FROM PIIPolicies
    ORDER BY PIIPolicies.policy_id
    LIMIT %s OFFSET %s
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
