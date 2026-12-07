-- database/researchinfo/sql/procedures/audit.sql
-- Shared stored procedures for audit logging (writing to QueryLog / DataChangeLog). Called by triggers and by features.
-- Session variables set by the backend: @aperio_user_id (who is acting), @aperio_query_id (log_query id to attach trigger-captured changes to).
-- SIGNAL MYSQL_ERRNO values are API status codes (the first three digits are the HTTP status), see query_executor.py.

USE aperio_research_catalog;

DELIMITER $$

CREATE PROCEDURE log_query(
    IN p_query_text TEXT,
    IN p_query_type VARCHAR(10),
    IN p_created_by INT,
    OUT p_query_id INT
)
COMMENT "Feature: Logs | Writes a QueryLog row (PII redacted by trigger) and returns its query_id. NULL p_query_type is inferred from the text."
BEGIN
    IF p_query_text IS NULL OR TRIM(p_query_text) = '' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A query log entry needs the query text.',
            MYSQL_ERRNO = 40015;
    ELSEIF p_query_type IS NOT NULL
        AND p_query_type NOT IN ('CREATE', 'UPDATE', 'DELETE', 'SELECT', 'ROLLBACK', 'INSERT') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'query_type must be CREATE, UPDATE, DELETE, SELECT, ROLLBACK or INSERT.',
            MYSQL_ERRNO = 40016;
    ELSEIF p_created_by IS NULL OR NOT EXISTS (SELECT 1 FROM Users WHERE user_id = p_created_by) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A query log entry needs an existing user.',
            MYSQL_ERRNO = 40017;
    END IF;

    INSERT INTO QueryLog (query_text, query_type, created_by)
        VALUES (p_query_text, p_query_type, p_created_by);
    SET p_query_id = LAST_INSERT_ID();
END$$

CREATE PROCEDURE log_experiment_result_change(
    IN p_action VARCHAR(10),
    IN p_result_id INT,
    IN p_experiment_id INT,
    IN p_research_id INT,
    IN p_old_value DECIMAL(10, 2),
    IN p_old_metric VARCHAR(10),
    IN p_old_desc TEXT,
    IN p_new_value DECIMAL(10, 2),
    IN p_new_metric VARCHAR(10),
    IN p_new_desc TEXT
)
COMMENT "Feature: Logs | Records an ExperimentResults INSERT/UPDATE/DELETE in DataChangeLog, under @aperio_query_id or a new QueryLog row. Pass the OLD row's values (NULL for INSERT) and the NEW row's (NULL for DELETE)."
proc: BEGIN
    DECLARE v_query_id INT DEFAULT NULL;
    DECLARE v_user_id INT;
    DECLARE v_old_data TEXT DEFAULT IF(p_action = 'INSERT', NULL,
        experiment_result_json(p_old_value, p_old_metric, p_old_desc));
    DECLARE v_updated_data TEXT DEFAULT IF(p_action = 'DELETE', NULL,
        experiment_result_json(p_new_value, p_new_metric, p_new_desc));

    IF p_action = 'UPDATE' AND CAST(v_old_data AS BINARY) = CAST(v_updated_data AS BINARY) THEN
        LEAVE proc;
    END IF;

    IF p_action <> 'DELETE'
        AND @aperio_query_id IS NOT NULL
        AND EXISTS (SELECT 1 FROM QueryLog WHERE query_id = @aperio_query_id)
        AND NOT EXISTS (
            SELECT 1 FROM DataChangeLog
                WHERE query_id = @aperio_query_id AND result_id = p_result_id
                  AND experiment_id = p_experiment_id AND research_id = p_research_id
        ) THEN
        SET v_query_id = @aperio_query_id;
    ELSE
        SET v_user_id = COALESCE(@aperio_user_id, (
            SELECT COALESCE(updated_by, created_by) FROM ExperimentDetails
                WHERE experiment_id = p_experiment_id AND research_id = p_research_id
        ));
        CALL log_query(
            CONCAT(p_action, ' ExperimentResults WHERE result_id = ', p_result_id,
                   ' AND experiment_id = ', p_experiment_id,
                   ' AND research_id = ', p_research_id,
                   ' -- captured by trigger',
                   IF(p_action = 'DELETE', CONCAT('; old values: ', v_old_data), '')),
            p_action, v_user_id, v_query_id);
    END IF;

    IF p_action <> 'DELETE' THEN
        INSERT INTO DataChangeLog (old_data, updated_data, query_id,
                                   result_id, experiment_id, research_id)
            VALUES (v_old_data, v_updated_data, v_query_id,
                    p_result_id, p_experiment_id, p_research_id);
    END IF;
END$$

DELIMITER ;
