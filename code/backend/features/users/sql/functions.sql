-- features/users/sql/functions.sql
-- SQL functions used only by the users feature. Move a function to database/researchinfo/sql/functions/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

CREATE FUNCTION is_active_user(p_user_id INT)
RETURNS BOOLEAN
READS SQL DATA
COMMENT "Feature: User Management | Checks that a user exists and is active."
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM Users
            WHERE user_id = p_user_id AND is_active = TRUE
    );
END$$

CREATE FUNCTION is_valid_email(p_email VARCHAR(50))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: User Management | Checks that an email has the form name@domain.tld."
BEGIN
    RETURN p_email IS NOT NULL
        AND p_email REGEXP '^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\\.[A-Za-z0-9-]+)*\\.[A-Za-z]{2,}$';
END$$

CREATE FUNCTION is_valid_username(p_username VARCHAR(30))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: User Management | Checks that a username is 3-30 letters, digits, '.', '_' or '-', starting with a letter."
BEGIN
    RETURN p_username IS NOT NULL
        AND p_username REGEXP '^[A-Za-z][A-Za-z0-9._-]{2,29}$';
END$$

-- Passwords arrive hashed, so this only rejects plain text. TODO: password policy table.
CREATE FUNCTION is_valid_password_hash(p_password VARCHAR(255))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: User Management | Checks that a password is a hash in PHC format (e.g. $argon2id$...)."
BEGIN
    RETURN p_password IS NOT NULL
        AND p_password REGEXP '^\\$[a-z0-9-]+\\$';
END$$

CREATE FUNCTION is_valid_user_type(p_user_type VARCHAR(20))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: User Management | Checks that a user type is 'Human' or 'AI Agent'."
BEGIN
    RETURN p_user_type IN ('Human', 'AI Agent');
END$$

DELIMITER ;
