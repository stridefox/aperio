USE aperio_research_catalog;

DELIMITER $$

CREATE TRIGGER research_entry_validate
BEFORE INSERT ON Research
FOR EACH ROW
BEGIN
    CALL validate_research(NEW.title, NEW.start_date, NEW.expected_end_date, NEW.actual_end_date);
    SET NEW.created_on = CURRENT_TIMESTAMP;
    SET NEW.created_by = CURRENT_USER();
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();

END$$

CREATE TRIGGER research_update_validate
BEFORE UPDATE ON Research
FOR EACH ROW
BEGIN
    CALL validate_research(NEW.title, NEW.start_date, NEW.expected_end_date, NEW.actual_end_date);
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
END$$


DELIMITER ;
 