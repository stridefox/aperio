/*
/features/roles/sql/triggers.sql

Implements triggers for the roles feature.
*/

USE aperio_research_catalog;

-- Reset delimiter for trigger creation
DELIMITER $$

/*
This trigger checks if the role_title already exists in the Roles table
*/
CREATE TRIGGER IF NOT EXISTS add_role_helper 
BEFORE INSERT ON Roles
FOR EACH ROW 
BEGIN
    -- Checks if the role_title already exists 
    SET @role_check = check_role_title_presence(NEW.role_title);
    
    IF @role_check = TRUE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'A role with this title already exists', MYSQL_ERRNO = 40930;
    END IF;
END $$


-- Reset delimiter to default
DELIMITER ;

-- Reset delimiter for trigger creation
DELIMITER $$ 

/*
This trigger checks if the role_id and permission_id already exists
in the RolesToPermissions table
*/
CREATE TRIGGER IF NOT EXISTS add_role_to_perm_helper 
BEFORE INSERT ON RolesToPermissions
FOR EACH ROW 
BEGIN
    
    -- Checks if the role_id and permission_id already exists 
    SET @role_check = check_role_presence(NEW.role_id);
    SET @permission_check = check_permission_presence(NEW.permission_id);
    SET @role_to_permission_check = check_role_to_permission_presence(NEW.role_id, NEW.permission_id);

    IF @role_check = FALSE OR @permission_check = FALSE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'The role or one of the permissions does not exist', MYSQL_ERRNO = 40030;
    END IF;

    IF @role_to_permission_check = TRUE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'The role already has this permission', MYSQL_ERRNO = 40931;
    END IF;
    
END $$

-- Reset delimiter to default
DELIMITER ;

-- Delimiter to create a trigger
DELIMITER $$ 

CREATE TRIGGER manage_critical_role_delete
BEFORE DELETE ON Roles
FOR EACH ROW
BEGIN
    -- Check if the role being deleted is a critical role
    SET @is_critical = check_role_criticality(OLD.role_id);
    
    IF @is_critical = TRUE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Critical roles cannot be deleted', MYSQL_ERRNO = 40330;
    END IF;
END $$

-- Reset delimiter to default
DELIMITER ;
