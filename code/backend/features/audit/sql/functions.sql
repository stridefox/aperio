-- features/audit/sql/functions.sql
-- SQL functions used only by the audit feature. Move a function to database/researchinfo/sql/functions/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

CREATE FUNCTION pii_policy_exists(
    p_title VARCHAR(64),
    p_description TEXT,
    p_exclude_policy_id INT
)
RETURNS BOOLEAN
READS SQL DATA
COMMENT "Feature: Logs | Checks if another policy has the same title or description. Pass NULL as p_exclude_policy_id for a new policy."
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM PIIPolicies
            WHERE (LOWER(TRIM(policy_title)) = LOWER(TRIM(p_title))
                   OR LOWER(TRIM(policy_description)) = LOWER(TRIM(p_description)))
              AND (p_exclude_policy_id IS NULL OR policy_id <> p_exclude_policy_id)
    );
END$$

CREATE FUNCTION pii_handler_exists(p_function_name VARCHAR(64))
RETURNS BOOLEAN
READS SQL DATA
COMMENT "Feature: Logs | Checks if a PII handler function (name starting with 'pii_') exists in this database."
BEGIN
    RETURN LEFT(p_function_name, 4) = 'pii_' AND EXISTS (
        SELECT 1 FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = DATABASE()
              AND ROUTINE_TYPE = 'FUNCTION'
              AND ROUTINE_NAME = p_function_name
    );
END$$

CREATE FUNCTION pii_pattern_is_valid(p_match_pattern VARCHAR(1024))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Logs | Checks that p_match_pattern is a non-blank regular expression MySQL can compile."
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION RETURN FALSE;
    IF p_match_pattern IS NULL OR TRIM(p_match_pattern) = '' THEN
        RETURN FALSE;
    END IF;
    RETURN REGEXP_LIKE('', p_match_pattern) IS NOT NULL;
END$$

DELIMITER ;
