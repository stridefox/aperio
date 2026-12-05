-- features/audit/sql/procedures.sql
-- Stored procedures used only by the audit feature. Move a procedure to database/researchinfo/sql/procedures/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

CREATE PROCEDURE validate_pii_policy(
    IN p_title VARCHAR(64),
    IN p_description TEXT,
    IN p_procedure_name VARCHAR(64),
    IN p_exclude_policy_id INT
)
COMMENT "Feature: Logs | Raises an error if a PII policy is blank, a duplicate, or has no existing handler procedure."
BEGIN
    IF p_title IS NULL OR TRIM(p_title) = '' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A PII policy needs a title.';
    ELSEIF p_description IS NULL OR TRIM(p_description) = '' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A PII policy needs a description.';
    ELSEIF pii_policy_exists(p_title, p_description, p_exclude_policy_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'A PII policy with this title or description already exists.';
    ELSEIF p_procedure_name IS NULL OR NOT pii_handler_exists(p_procedure_name) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'A PII policy needs procedure_name to name an existing procedure starting with "pii_".';
    END IF;
END$$

DELIMITER ;
