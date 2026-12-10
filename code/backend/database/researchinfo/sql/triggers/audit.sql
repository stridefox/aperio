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
        NULL, NULL, NULL,
        NEW.result_value, NEW.metric, NEW.result_desc);
END$$

CREATE TRIGGER experiment_results_after_update
AFTER UPDATE ON ExperimentResults
FOR EACH ROW
BEGIN
    CALL log_experiment_result_change('UPDATE',
        NEW.result_id, NEW.experiment_id, NEW.research_id,
        OLD.result_value, OLD.metric, OLD.result_desc,
        NEW.result_value, NEW.metric, NEW.result_desc);
END$$

CREATE TRIGGER experiment_results_after_delete
AFTER DELETE ON ExperimentResults
FOR EACH ROW
BEGIN
    CALL log_experiment_result_change('DELETE',
        OLD.result_id, OLD.experiment_id, OLD.research_id,
        OLD.result_value, OLD.metric, OLD.result_desc,
        NULL, NULL, NULL);
END$$

CREATE TRIGGER experiment_details_before_delete
BEFORE DELETE ON ExperimentDetails
FOR EACH ROW
BEGIN
    CALL log_experiment_results_removal(
        CONCAT('ExperimentDetails WHERE experiment_id = ', OLD.experiment_id,
               ' AND research_id = ', OLD.research_id),
        OLD.research_id, OLD.experiment_id, COALESCE(OLD.updated_by, OLD.created_by));
END$$

CREATE TRIGGER research_before_delete
BEFORE DELETE ON Research
FOR EACH ROW
BEGIN
    CALL log_experiment_results_removal(
        CONCAT('Research WHERE research_id = ', OLD.research_id),
        OLD.research_id, NULL, COALESCE(OLD.updated_by, OLD.created_by));
END$$

DELIMITER ;
