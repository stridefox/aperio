-- features/audit/sql/triggers.sql
-- Triggers used only by the audit feature. Move a trigger to database/researchinfo/sql/triggers/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

-- Both triggers call validate_pii_policy, which SIGNALs if the policy already exists
-- (pii_policy_exists) and otherwise allows the row only if its handler function
-- exists (pii_handler_exists) and its match_pattern is a valid regex.

CREATE TRIGGER pii_policies_before_insert
BEFORE INSERT ON PIIPolicies
FOR EACH ROW
BEGIN
    SET NEW.policy_title = TRIM(NEW.policy_title);
    CALL validate_pii_policy(NEW.policy_title, NEW.policy_description,
                             NEW.function_name, NEW.match_pattern, NULL);
END$$

CREATE TRIGGER pii_policies_before_update
BEFORE UPDATE ON PIIPolicies
FOR EACH ROW
BEGIN
    SET NEW.policy_title = TRIM(NEW.policy_title);
    CALL validate_pii_policy(NEW.policy_title, NEW.policy_description,
                             NEW.function_name, NEW.match_pattern, OLD.policy_id);
    SET NEW.updated_at = CURRENT_TIMESTAMP;
END$$

CREATE TRIGGER query_log_before_insert
BEFORE INSERT ON QueryLog
FOR EACH ROW
BEGIN
    DECLARE v_query_text TEXT DEFAULT NEW.query_text;
    DECLARE v_policy_ids JSON;

    IF v_query_text IS NULL OR TRIM(v_query_text) = '' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A query log entry needs the query text.',
            MYSQL_ERRNO = 40015;
    END IF;

    SET NEW.query_type = COALESCE(NEW.query_type, infer_query_type(v_query_text));
    CALL apply_pii_policies(v_query_text, v_policy_ids);
    SET NEW.query_text = v_query_text;
    SET NEW.created_at = CURRENT_TIMESTAMP;
    SET @aperio_query_pii_ids = v_policy_ids;
END$$

-- The BEFORE INSERT triggers redact the text but can't write the join rows yet (the log row
-- doesn't exist and QueryLog's query_id isn't assigned), so they pass the policy IDs to the
-- AFTER INSERT triggers in @aperio_query_pii_ids / @aperio_change_pii_ids.

CREATE TRIGGER query_log_after_insert
AFTER INSERT ON QueryLog
FOR EACH ROW
BEGIN
    INSERT INTO QueryLogPIIPolicies (query_id, policy_id)
        SELECT DISTINCT NEW.query_id, ids.policy_id
            FROM JSON_TABLE(COALESCE(@aperio_query_pii_ids, JSON_ARRAY()), '$[*]'
                            COLUMNS (policy_id INT PATH '$')) AS ids;
    SET @aperio_query_pii_ids = NULL;
END$$

CREATE TRIGGER query_log_before_update
BEFORE UPDATE ON QueryLog
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'QueryLog is append-only: entries cannot be changed.',
        MYSQL_ERRNO = 40311;
END$$

CREATE TRIGGER query_log_before_delete
BEFORE DELETE ON QueryLog
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'QueryLog is append-only: entries cannot be deleted.',
        MYSQL_ERRNO = 40312;
END$$

CREATE TRIGGER data_change_log_before_insert
BEFORE INSERT ON DataChangeLog
FOR EACH ROW
BEGIN
    DECLARE v_old_data TEXT DEFAULT NEW.old_data;
    DECLARE v_updated_data TEXT DEFAULT NEW.updated_data;
    DECLARE v_old_policy_ids JSON;
    DECLARE v_updated_policy_ids JSON;

    CALL apply_pii_policies(v_old_data, v_old_policy_ids);
    CALL apply_pii_policies(v_updated_data, v_updated_policy_ids);
    SET NEW.old_data = v_old_data;
    SET NEW.updated_data = v_updated_data;
    SET @aperio_change_pii_ids = JSON_MERGE_PRESERVE(v_old_policy_ids, v_updated_policy_ids);
END$$

CREATE TRIGGER data_change_log_after_insert
AFTER INSERT ON DataChangeLog
FOR EACH ROW
BEGIN
    INSERT INTO DataChangePIIPolicies (query_id, result_id, experiment_id, research_id, policy_id)
        SELECT DISTINCT NEW.query_id, NEW.result_id, NEW.experiment_id, NEW.research_id, ids.policy_id
            FROM JSON_TABLE(COALESCE(@aperio_change_pii_ids, JSON_ARRAY()), '$[*]'
                            COLUMNS (policy_id INT PATH '$')) AS ids;
    SET @aperio_change_pii_ids = NULL;
END$$

CREATE TRIGGER data_change_log_before_update
BEFORE UPDATE ON DataChangeLog
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'DataChangeLog is append-only: entries cannot be changed.',
        MYSQL_ERRNO = 40311;
END$$

CREATE TRIGGER data_change_log_before_delete
BEFORE DELETE ON DataChangeLog
FOR EACH ROW
BEGIN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'DataChangeLog is append-only: entries cannot be deleted.',
        MYSQL_ERRNO = 40312;
END$$

DELIMITER ;
