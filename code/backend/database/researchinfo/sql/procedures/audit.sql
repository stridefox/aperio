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

    IF @aperio_query_id IS NOT NULL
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
                   ' -- captured by trigger'),
            p_action, v_user_id, v_query_id);
    END IF;

    INSERT INTO DataChangeLog (old_data, updated_data, query_id,
                               result_id, experiment_id, research_id)
        VALUES (v_old_data, v_updated_data, v_query_id,
                p_result_id, p_experiment_id, p_research_id);
END$$

CREATE PROCEDURE log_experiment_results_removal(
    IN p_deleted_row TEXT,
    IN p_research_id INT,
    IN p_experiment_id INT,
    IN p_fallback_user_id INT
)
COMMENT "Feature: Logs | Logs the ExperimentResults a cascade is about to delete (no triggers fire on cascaded rows), all under one QueryLog row. NULL p_experiment_id means every experiment of the research."
BEGIN
    DECLARE v_done BOOLEAN DEFAULT FALSE;
    DECLARE v_saved_query_id INT DEFAULT @aperio_query_id;
    DECLARE v_query_id INT;
    DECLARE v_result_id, v_experiment_id INT;
    DECLARE v_value DECIMAL(10, 2);
    DECLARE v_metric VARCHAR(10);
    DECLARE v_desc TEXT;
    DECLARE c_results CURSOR FOR
        SELECT result_id, experiment_id, result_value, metric, result_desc FROM ExperimentResults
            WHERE research_id = p_research_id
              AND (p_experiment_id IS NULL OR experiment_id = p_experiment_id);
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = TRUE;

    IF EXISTS (SELECT 1 FROM ExperimentResults
                   WHERE research_id = p_research_id
                     AND (p_experiment_id IS NULL OR experiment_id = p_experiment_id)) THEN
        IF @aperio_query_id IS NULL OR NOT EXISTS (SELECT 1 FROM QueryLog WHERE query_id = @aperio_query_id) THEN
            CALL log_query(CONCAT('DELETE ', p_deleted_row, ' -- captured by trigger'),
                           'DELETE', COALESCE(@aperio_user_id, p_fallback_user_id), v_query_id);
            SET @aperio_query_id = v_query_id;
        END IF;

        OPEN c_results;
        read_loop: LOOP
            FETCH c_results INTO v_result_id, v_experiment_id, v_value, v_metric, v_desc;
            IF v_done THEN
                LEAVE read_loop;
            END IF;
            CALL log_experiment_result_change('DELETE', v_result_id, v_experiment_id, p_research_id,
                                              v_value, v_metric, v_desc, NULL, NULL, NULL);
        END LOOP;
        CLOSE c_results;

        SET @aperio_query_id = v_saved_query_id;
    END IF;
END$$

DELIMITER ;
