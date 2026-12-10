/*
/features/roles/sql/triggers.sql

Implements triggers for the roles feature.
*/

USE aperio_research_catalog;

-- Reset delimiter for trigger creation
DELIMITER $$

/*
This trigger checks if the role_title and role_description already exists
in the Roles table
*/
CREATE TRIGGER IF NOT EXISTS add_role_helper 
BEFORE INSERT ON Roles
FOR EACH ROW 
BEGIN
    -- Checks if the role_title and role_description already exists 
    SET @role_check = SELECT check_role_title_presence(OLD.role_title);
    SET @role_description_check = SELECT check_role_description_presence(OLD.role_description);
    
    IF @role_check = TRUE OR @role_description_check = TRUE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Role already exists';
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
    SET @role_check = SELECT check_role_presence(OLD.role_id);
    SET @permission_check = SELECT check_permission_presence(OLD.permission_id);
    SET @role_to_permission_check = SELECT check_role_to_permission_presence(OLD.role_id, OLD.permission_id);

    IF @role_check = FALSE OR @permission_check = FALSE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Role or permission does not exist';
    END IF;

    IF @role_to_permission_check = TRUE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Role to permission mapping already exists';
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
    SET @is_critical = SELECT check_role_criticality(OLD.role_id);
    
    IF @is_critical = TRUE THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Cannot delete a critical role';
    END IF;
END $$

