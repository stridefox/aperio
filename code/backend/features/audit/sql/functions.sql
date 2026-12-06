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

CREATE FUNCTION pii_handler_exists(p_procedure_name VARCHAR(64))
RETURNS BOOLEAN
READS SQL DATA
COMMENT "Feature: Logs | Checks if a PII handler procedure (name starting with 'pii_') exists in this database."
BEGIN
    RETURN LEFT(p_procedure_name, 4) = 'pii_' AND EXISTS (
        SELECT 1 FROM information_schema.ROUTINES
            WHERE ROUTINE_SCHEMA = DATABASE()
              AND ROUTINE_TYPE = 'PROCEDURE'
              AND ROUTINE_NAME = p_procedure_name
    );
END$$

DELIMITER ;
