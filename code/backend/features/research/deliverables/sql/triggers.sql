USE aperio_research_catalog;

DELIMITER $$


CREATE TRIGGER deliverable_validate_and_fill
BEFORE INSERT ON Deliverables
FOR EACH ROW
BEGIN
    IF (dates_in_correct_dir(NEW.started_on, NEW.original_due) = FALSE) THEN 
    SET NEW.original_due = CURRENT_DATE;
    SET NEW.started_on = CURRENT_DATE;
    SET NEW.completion_date = NULL;
    SET NEW.completion_status = 'In-progress';
    SET NEW.notes = CONCAT_WS(' + ', NEW.notes, '[SYS: Original due and start date out of order, auto-reset to today.]');
    END IF;   
    SET NEW.created_by = COALESCE(NEW.created_by, @aperio_user_id);
    -- TODO: Validation behavior 
END$$

CREATE TRIGGER deliverable_update
BEFORE UPDATE ON Deliverables
FOR EACH ROW
BEGIN
    IF (dates_in_correct_dir(NEW.started_on, NEW.original_due) = FALSE) THEN 
    SET NEW.original_due = OLD.original_due;
    SET NEW.started_on = OLD.started_on;
    SET NEW.notes = CONCAT_WS(' + ', NEW.notes, '[SYS: Updated due and start date out of order, auto-reset to old values.]');
    END IF;   
    SET NEW.updated_at = CURRENT_TIMESTAMP;
    SET NEW.updated_by = COALESCE(@aperio_user_id, NEW.updated_by);
END$$

CREATE TRIGGER taskassignment_create
BEFORE INSERT ON TaskAssignment
FOR EACH ROW
BEGIN
    SET NEW.created_at = CURRENT_TIMESTAMP;
    SET NEW.created_by = COALESCE(NEW.created_by, @aperio_user_id);
    SET NEW.updated_at = CURRENT_TIMESTAMP;
    SET NEW.updated_by = COALESCE(@aperio_user_id, NEW.updated_by);
END$$

CREATE TRIGGER taskassignment_update
BEFORE UPDATE ON TaskAssignment
FOR EACH ROW
BEGIN
    SET NEW.updated_at = CURRENT_TIMESTAMP;
    SET NEW.updated_by = COALESCE(@aperio_user_id, NEW.updated_by);
END$$


DELIMITER ;