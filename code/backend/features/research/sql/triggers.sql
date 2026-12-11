USE aperio_research_catalog;

DELIMITER $$

CREATE TRIGGER research_entry_validate
BEFORE INSERT ON Research
FOR EACH ROW
BEGIN
    CALL validate_research(NEW.project_title, NEW.started_on, NEW.expected_end_time, NEW.actual_end_time, NULL);
    SET NEW.created_at = CURRENT_TIMESTAMP;
    SET NEW.created_by = COALESCE(NEW.created_by, @aperio_user_id);
    SET NEW.updated_at = CURRENT_TIMESTAMP;
    SET NEW.updated_by = COALESCE(@aperio_user_id, NEW.updated_by);

END$$

CREATE TRIGGER research_update_validate
BEFORE UPDATE ON Research
FOR EACH ROW
BEGIN
    CALL validate_research(NEW.project_title, NEW.started_on, NEW.expected_end_time, NEW.actual_end_time, OLD.research_id);
    SET NEW.updated_at = CURRENT_TIMESTAMP;
    SET NEW.updated_by = COALESCE(@aperio_user_id, NEW.updated_by);
END$$


CREATE TRIGGER map_maker
BEFORE INSERT ON UserToResearch
FOR EACH ROW
BEGIN
    SET NEW.created_by = COALESCE(NEW.created_by, @aperio_user_id);
END$$


DELIMITER ;
 