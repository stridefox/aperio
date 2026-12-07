-- features/audit/sql/procedures.sql
-- Stored procedures used only by the audit feature. Move a procedure to database/researchinfo/sql/procedures/ once another feature needs it.
-- SIGNAL MYSQL_ERRNO values are API status codes (the first three digits are the HTTP status), see query_executor.py.

USE aperio_research_catalog;

DELIMITER $$

CREATE PROCEDURE validate_pii_policy(
    IN p_title VARCHAR(64),
    IN p_description TEXT,
    IN p_function_name VARCHAR(64),
    IN p_match_pattern VARCHAR(1024),
    IN p_exclude_policy_id INT
)
COMMENT "Feature: Logs | Raises an error if a PII policy is blank, a duplicate, has no existing handler function, or has an invalid match_pattern."
BEGIN
    IF p_title IS NULL OR TRIM(p_title) = '' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A PII policy needs a title.',
            MYSQL_ERRNO = 40011;
    ELSEIF p_description IS NULL OR TRIM(p_description) = '' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A PII policy needs a description.',
            MYSQL_ERRNO = 40012;
    ELSEIF pii_policy_exists(p_title, p_description, p_exclude_policy_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'A PII policy with this title or description already exists.',
            MYSQL_ERRNO = 40911;
    ELSEIF p_function_name IS NULL OR NOT pii_handler_exists(p_function_name) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'A PII policy needs function_name to name an existing function starting with "pii_".',
            MYSQL_ERRNO = 40013;
    ELSEIF NOT pii_pattern_is_valid(p_match_pattern) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'A PII policy needs match_pattern to be a valid regular expression.',
            MYSQL_ERRNO = 40014;
    END IF;
END$$

DELIMITER ;
