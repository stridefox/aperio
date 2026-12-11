/*
/features/permissions/sql/functions.sql

Implementing functions for the permissions feature
*/

USE aperio_research_catalog;

-- Delimiter to allow semicolons within functions
DELIMITER $$

CREATE FUNCTION check_permission_criticality(p_permission_id INT)
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE result BOOLEAN DEFAULT FALSE;
    
    SELECT is_critical INTO result
    FROM Permissions
    WHERE permission_id = p_permission_id;
    
    RETURN result;
END $$

-- Reset delimiter to default
DELIMITER ;

-- Set delimiter back to default for subsequent functions
DELIMITER $$

CREATE FUNCTION check_permission_exists(p_permission_id INT)
RETURNS BOOLEAN 
DETERMINISTIC 
READS SQL DATA 
BEGIN 
    DECLARE result BOOLEAN DEFAULT FALSE;
    
    SELECT CASE 
        WHEN EXISTS (
            SELECT 1 
            FROM Permissions 
            WHERE permission_id = p_permission_id
        ) THEN TRUE
        ELSE FALSE
    END INTO result;
    
    RETURN result;
END $$

-- Reset delimiter to default
DELIMITER ;

