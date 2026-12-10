/*
/features/permissions/sql/procedures.sql

Implements the procedures for the permissions feature
*/

USE aperio_research_catalog;

-- Delimiter to allow semicolons within procedures
DELIMITER $$

/*
Create a procedure to handle permission criticality changes
*/
CREATE PROCEDURE handle_permission_criticality_change(
    IN p_permission_id INT,
    IN p_new_criticality BOOLEAN
)
BEGIN
    SET @permission_exists_check = (SELECT check_permission_exists(p_permission_id));
    
    IF @permission_exists_check THEN
        -- Lets check_permission_criticality_update allow this change
        SET @aperio_criticality_change = TRUE;
        UPDATE Permissions
        SET is_critical = p_new_criticality
        WHERE permission_id = p_permission_id;
        SET @aperio_criticality_change = NULL;
    ELSE
        -- Permission does not exist, handle accordingly
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Permission does not exist', MYSQL_ERRNO = 40400;
    END IF;
END$$

DELIMITER ;

