/*
/features/roles/sql/procedures.sql

Implements stored procedures for the roles feature.
*/

USE aperio_research_catalog;

-- Delimiter to handle the procedure body
DELIMITER $$

CREATE PROCEDURE update_role_criticality (
    IN p_role_id INT, 
    IN p_is_critical BOOLEAN
)
BEGIN 
    UPDATE Roles 
    SET is_critical = p_is_critical 
    WHERE role_id = p_role_id;
END $$

-- Reset delimiter
DELIMITER ;

