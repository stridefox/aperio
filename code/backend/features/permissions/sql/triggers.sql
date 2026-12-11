/*
/features/permissions/sql/triggers.sql

Implementing triggers for the permissions feature
*/

USE aperio_research_catalog;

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
        SET MESSAGE_TEXT = 'Critical permissions cannot be deleted', MYSQL_ERRNO = 40331;
    END IF;
END$$

-- Trigger to check permission criticality before update
CREATE TRIGGER check_permission_criticality_update
BEFORE UPDATE ON Permissions
FOR EACH ROW
BEGIN
    -- Only handle_permission_criticality_change may make a permission critical
    IF NEW.is_critical = TRUE AND OLD.is_critical = FALSE
        AND @aperio_criticality_change IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Use handle_permission_criticality_change to make a permission critical', MYSQL_ERRNO = 40332;
    END IF;
END$$

DELIMITER ;
