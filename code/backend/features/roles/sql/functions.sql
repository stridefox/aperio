/*
/features/roles/sql/functions.sql

Implements functions for the roles feature.
*/

USE aperio_research_catalog;

-- Delimiter to handle the function body
DELIMITER $$

CREATE FUNCTION check_role_title_presence (p_role_title VARCHAR(30))
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE role_count INT;
    
    SELECT COUNT(*) INTO role_count 
    FROM Roles 
    WHERE role_title = p_role_title;
    
    RETURN IF(role_count > 0, TRUE, FALSE);
END$$

-- Reset delimiter to default
DELIMITER ;

-- Delimiter to handle function body for next function
DELIMITER $$

CREATE FUNCTION check_role_description_presence (p_role_description TEXT)
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE role_count INT;
    
    SELECT COUNT(*) INTO role_count 
    FROM Roles 
    WHERE role_description = p_role_description;
    
    RETURN IF(role_count > 0, TRUE, FALSE);
END$$

-- Reset delimiter to default
DELIMITER ;

-- Delimiter to handle function body for next function
DELIMITER $$

CREATE FUNCTION check_role_criticality (p_role_id INT)
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE role_criticality BOOLEAN;
    
    SELECT is_critical INTO role_criticality 
    FROM Roles 
    WHERE role_id = p_role_id;
    
    RETURN role_criticality;
END$$

-- Reset delimiter to default
DELIMITER ;

-- Delimiter to handle function body for next function
DELIMITER $$

CREATE FUNCTION check_role_presence(p_role_id INT)
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE role_check BOOLEAN;
    
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM Roles 
                WHERE role_id = p_role_id)
        THEN TRUE 
        ELSE FALSE 
        END INTO role_check;
    
    RETURN role_check;
END$$

-- Reset delimiter to default
DELIMITER ;

-- Delimiter to handle function body for next function
DELIMITER $$

CREATE FUNCTION check_permission_presence(p_permission_id INT)
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE permission_check BOOLEAN;
    
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM Permissions 
                WHERE permission_id = p_permission_id)
        THEN TRUE 
        ELSE FALSE 
        END INTO permission_check;
    
    RETURN permission_check;
END$$

-- Reset delimiter to default
DELIMITER ;

-- Delimiter to handle function body for next function
DELIMITER $$

CREATE FUNCTION check_role_to_permission_presence(p_role_id INT, p_permission_id INT)
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE role_to_permission_check BOOLEAN;
    
    SELECT CASE 
        WHEN EXISTS (
            SELECT * FROM RolesToPermissions 
                WHERE role_id = p_role_id AND permission_id = p_permission_id)
        THEN TRUE 
        ELSE FALSE 
        END INTO role_to_permission_check;
    
    RETURN role_to_permission_check;
END$$

-- Reset delimiter to default
DELIMITER ;




