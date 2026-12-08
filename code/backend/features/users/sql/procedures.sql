-- features/users/sql/procedures.sql
-- Stored procedures used only by the users feature. Move a procedure to database/researchinfo/sql/procedures/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

CREATE PROCEDURE validate_user(
    IN p_username VARCHAR(30),
    IN p_email VARCHAR(50),
    IN p_password VARCHAR(255),
    IN p_user_type VARCHAR(20)
)
COMMENT "Feature: User Management | Raises an error naming the first invalid user field."
BEGIN
    IF NOT is_valid_username(p_username) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'Invalid username: use 3-30 letters, digits, ".", "_" or "-", starting with a letter.';
    END IF;

    IF NOT is_valid_email(p_email) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid email address.';
    END IF;

    IF NOT is_valid_password_hash(p_password) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'Invalid password: passwords must be hashed before they are stored.';
    END IF;

    IF NOT is_valid_user_type(p_user_type) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'Invalid user type: must be "Human" or "AI Agent".';
    END IF;
END$$

CREATE PROCEDURE update_user(
    IN p_user_id INT,
    IN p_username VARCHAR(30),
    IN p_email VARCHAR(50),
    IN p_password VARCHAR(255),
    IN p_first_name VARCHAR(30),
    IN p_last_name VARCHAR(30),
    IN p_user_type VARCHAR(20),
    IN p_updated_by INT
)
COMMENT "Feature: User Management | Updates a user's details; NULL keeps the current value."
BEGIN
    IF NOT EXISTS (SELECT 1 FROM Users WHERE user_id = p_user_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User not found.';
    END IF;

    IF NOT is_active_user(p_updated_by) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'updated_by must be an existing, active user.';
    END IF;

    UPDATE Users
        SET username   = COALESCE(p_username, username),
            email      = COALESCE(p_email, email),
            password   = COALESCE(p_password, password),
            first_name = COALESCE(p_first_name, first_name),
            last_name  = COALESCE(p_last_name, last_name),
            user_type  = COALESCE(p_user_type, user_type),
            updated_by = p_updated_by,
            updated_at = CURRENT_TIMESTAMP
        WHERE user_id = p_user_id;
END$$

CREATE PROCEDURE reassign_users_role(
    IN p_user_ids JSON,
    IN p_new_role_id INT,
    IN p_updated_by INT
)
COMMENT "Feature: User Management | Moves the users in a JSON array of ids (e.g. '[2, 5]') to a new role; all or none."
BEGIN
    DECLARE v_requested INT;
    DECLARE v_found INT;

    IF p_user_ids IS NULL
        OR JSON_TYPE(p_user_ids) <> 'ARRAY'
        OR JSON_LENGTH(p_user_ids) = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'p_user_ids must be a non-empty JSON array of user ids.';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM Roles WHERE role_id = p_new_role_id) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Role not found.';
    END IF;

    IF NOT is_active_user(p_updated_by) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'updated_by must be an existing, active user.';
    END IF;

    SELECT COUNT(*), COUNT(u.user_id)
        INTO v_requested, v_found
        FROM JSON_TABLE(p_user_ids, '$[*]' COLUMNS (user_id INT PATH '$')) AS ids
        LEFT JOIN Users u ON u.user_id = ids.user_id;

    IF v_found <> v_requested THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'One or more user ids are null or do not exist; no users were reassigned.';
    END IF;

    UPDATE Users u
        JOIN JSON_TABLE(p_user_ids, '$[*]' COLUMNS (user_id INT PATH '$')) AS ids
            ON u.user_id = ids.user_id
        SET u.role_id    = p_new_role_id,
            u.updated_by = p_updated_by,
            u.updated_at = CURRENT_TIMESTAMP;
END$$

CREATE PROCEDURE toggle_user_active(
    IN p_user_id INT,
    IN p_updated_by INT
)
COMMENT "Feature: User Management | Switches a user between active and inactive; users cannot deactivate themselves."
BEGIN
    DECLARE v_is_active BOOLEAN;

    SELECT is_active INTO v_is_active
        FROM Users WHERE user_id = p_user_id;

    IF v_is_active IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'User not found.';
    END IF;

    IF NOT is_active_user(p_updated_by) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'updated_by must be an existing, active user.';
    END IF;

    IF v_is_active AND p_user_id = p_updated_by THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT =
            'Users cannot deactivate their own account.';
    END IF;

    UPDATE Users
        SET is_active  = NOT v_is_active,
            updated_by = p_updated_by,
            updated_at = CURRENT_TIMESTAMP
        WHERE user_id = p_user_id;
END$$

DELIMITER ;
