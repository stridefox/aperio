-- database/researchinfo/sql/procedures/pii.sql
-- Shared stored procedure that applies every PII policy to a piece of text. Called by the audit log triggers.

USE aperio_research_catalog;

DELIMITER $$

CREATE PROCEDURE apply_pii_policies(INOUT p_text TEXT, OUT p_policy_ids JSON)
COMMENT "Feature: Logs | For each PIIPolicies row whose match_pattern matches p_text, replaces p_text with its handler function's result; p_policy_ids is a JSON array of every policy that changed it (empty if none)."
BEGIN
    DECLARE v_done BOOLEAN DEFAULT FALSE;
    DECLARE v_policy_id INT;
    DECLARE v_function_name VARCHAR(64);
    DECLARE v_match_pattern VARCHAR(1024);
    DECLARE v_before TEXT;
    DECLARE policy_cursor CURSOR FOR
        SELECT policy_id, function_name, match_pattern FROM PIIPolicies ORDER BY policy_id;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = TRUE;

    SET p_policy_ids = JSON_ARRAY();

    IF p_text IS NOT NULL THEN
        OPEN policy_cursor;
        policy_loop: LOOP
            FETCH policy_cursor INTO v_policy_id, v_function_name, v_match_pattern;
            IF v_done THEN
                LEAVE policy_loop;
            END IF;

            IF REGEXP_LIKE(p_text, v_match_pattern, 'i') THEN
                SET v_before = p_text;
                SET p_text = pii_apply_handler(v_function_name, p_text);
                IF CAST(p_text AS BINARY) <> CAST(v_before AS BINARY) THEN
                    SET p_policy_ids = JSON_ARRAY_APPEND(p_policy_ids, '$', v_policy_id);
                END IF;
            END IF;
        END LOOP;
        CLOSE policy_cursor;
    END IF;
END$$

DELIMITER ;
