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
    -- Clears the flag below even if the update fails, since pooled connections keep session variables
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        SET @aperio_criticality_change = NULL;
        RESIGNAL;
    END;

    SET @permission_exists_check = (SELECT check_permission_exists(p_permission_id));
    
    IF @permission_exists_check THEN
        -- Lets check_permission_criticality_update allow this change
        SET @aperio_criticality_change = TRUE;
        UPDATE Permissions
        SET is_critical = p_new_criticality
        WHERE permission_id = p_permission_id;
        SET @aperio_criticality_change = NULL;
    ELSE
        -- MYSQL_ERRNO is the API status code (404), as in the other features' SIGNALs; see query_executor.py
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Permission does not exist', MYSQL_ERRNO = 40400;
    END IF;
END$$

DELIMITER ;

