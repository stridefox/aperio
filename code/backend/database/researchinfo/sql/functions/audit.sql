-- database/researchinfo/sql/functions/audit.sql
-- Shared SQL functions for audit logging (QueryLog / DataChangeLog).

USE aperio_research_catalog;

DELIMITER $$

CREATE FUNCTION infer_query_type(p_query_text TEXT)
RETURNS VARCHAR(10)
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Returns the QueryLog.query_type for a statement from its first keyword, or NULL if it is not one of them."
BEGIN
    DECLARE v_keyword VARCHAR(16) DEFAULT UPPER(REGEXP_SUBSTR(TRIM(p_query_text), '^[A-Za-z]+'));
    RETURN IF(v_keyword IN ('CREATE', 'UPDATE', 'DELETE', 'SELECT', 'ROLLBACK', 'INSERT'),
              v_keyword, NULL);
END$$

CREATE FUNCTION experiment_result_json(
    p_result_value DECIMAL(10, 2),
    p_result_value_unit VARCHAR(10),
    p_result_desc TEXT
)
RETURNS TEXT
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Serialises the data columns of an ExperimentResults row for DataChangeLog."
BEGIN
    RETURN CAST(JSON_OBJECT(
        'result_value', p_result_value,
        'result_value_unit', p_result_value_unit,
        'result_desc', p_result_desc
    ) AS CHAR);
END$$

DELIMITER ;
