USE aperio_research_catalog;

DELIMITER $$

CREATE TRIGGER research_entry_validate
BEFORE INSERT ON Research
FOR EACH ROW
BEGIN
    CALL validate_research(NEW.project_title, NEW.started_on, NEW.expected_end_time, NEW.actual_end_time);
    SET NEW.created_at = CURRENT_TIMESTAMP;
    SET NEW.created_by = CURRENT_USER();
    SET NEW.updated_at = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();

END$$

CREATE TRIGGER research_update_validate
BEFORE UPDATE ON Research
FOR EACH ROW
BEGIN
    CALL validate_research(NEW.project_title, NEW.started_on, NEW.expected_end_time, NEW.actual_end_time);
    SET NEW.updated_at = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
END$$


DELIMITER ;
 