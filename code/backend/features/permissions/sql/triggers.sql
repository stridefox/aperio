/*
/features/permissions/sql/triggers.sql

Implementing triggers for the permissions feature
*/

-- Delimiter to allow semicolons within triggers
DELIMITER $$

-- Trigger to check permission criticality before delete
CREATE TRIGGER prevent_criticality_delete
BEFORE DELETE ON Permissions
FOR EACH ROW
BEGIN
    -- Check criticality 
    SET @is_critical = check_permission_criticality(OLD.permission_id);
    
    IF @is_critical = TRUE THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Critical permissions cannot be deleted directly. Use the appropriate procedure.';
    END IF;
END$$

-- Trigger to check permission criticality before update
CREATE TRIGGER check_permission_criticality_update
BEFORE UPDATE ON Permissions
FOR EACH ROW
BEGIN
    -- Check criticality 
    SET @is_critical = check_permission_criticality(NEW.permission_id);
    
    IF @is_critical = TRUE AND OLD.is_critical = FALSE THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Cannot make a permission critical. Use the appropriate procedure.';
    END IF;
END$$

DELIMITER ;
