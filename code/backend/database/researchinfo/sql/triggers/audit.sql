-- database/researchinfo/sql/triggers/audit.sql
-- Triggers on the research catalog tables that record data changes in QueryLog / DataChangeLog.

USE aperio_research_catalog;

DELIMITER $$

CREATE TRIGGER experiment_results_after_insert
AFTER INSERT ON ExperimentResults
FOR EACH ROW
BEGIN
    CALL log_experiment_result_change('INSERT',
        NEW.result_id, NEW.experiment_id, NEW.research_id,
        NULL,
        experiment_result_json(NEW.result_value, NEW.result_value_unit, NEW.result_desc));
END$$

CREATE TRIGGER experiment_results_after_update
AFTER UPDATE ON ExperimentResults
FOR EACH ROW
BEGIN
    DECLARE v_old_data TEXT DEFAULT
        experiment_result_json(OLD.result_value, OLD.result_value_unit, OLD.result_desc);
    DECLARE v_new_data TEXT DEFAULT
        experiment_result_json(NEW.result_value, NEW.result_value_unit, NEW.result_desc);
    IF CAST(v_old_data AS BINARY) <> CAST(v_new_data AS BINARY) THEN
        CALL log_experiment_result_change('UPDATE',
            NEW.result_id, NEW.experiment_id, NEW.research_id,
            v_old_data, v_new_data);
    END IF;
END$$

CREATE TRIGGER experiment_results_after_delete
AFTER DELETE ON ExperimentResults
FOR EACH ROW
BEGIN
    CALL log_experiment_result_change('DELETE',
        OLD.result_id, OLD.experiment_id, OLD.research_id,
        experiment_result_json(OLD.result_value, OLD.result_value_unit, OLD.result_desc),
        NULL);
END$$

DELIMITER ;
