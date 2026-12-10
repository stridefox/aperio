/*
/features/roles/sql/procedures.sql

Implements stored procedures for the roles feature.
*/

USE aperio_research_catalog;

-- Delimiter to handle the procedure body
DELIMITER $$

CREATE PROCEDURE update_role_criticality (
    IN p_role_id INT, 
    IN p_criticality BOOLEAN
)
BEGIN 
    UPDATE Roles 
    SET criticality = p_criticality 
    WHERE role_id = p_role_id;
END $$

-- Reset delimiter
DELIMITER ;

