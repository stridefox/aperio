/*
/features/permissions/sql/procedures.sql

Implements the procedures for the permissions feature
*/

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
        -- Permission exists, proceed with update
        UPDATE Permissions
        SET is_critical = p_new_criticality
        WHERE permission_id = p_permission_id;
    ELSE
        -- Permission does not exist, handle accordingly
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Permission does not exist';
    END IF;
END$$

DELIMITER ;

