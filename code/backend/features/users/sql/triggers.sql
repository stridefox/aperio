-- features/users/sql/triggers.sql
-- Triggers used only by the users feature. Move a trigger to database/researchinfo/sql/triggers/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

CREATE TRIGGER users_before_insert
BEFORE INSERT ON Users
FOR EACH ROW
BEGIN
    SET NEW.username = TRIM(NEW.username);
    SET NEW.email = TRIM(NEW.email);
    CALL validate_user(NEW.username, NEW.email, NEW.password, NEW.user_type);
END$$

CREATE TRIGGER users_before_update
BEFORE UPDATE ON Users
FOR EACH ROW
BEGIN
    SET NEW.username = TRIM(NEW.username);
    SET NEW.email = TRIM(NEW.email);
    CALL validate_user(NEW.username, NEW.email, NEW.password, NEW.user_type);
    SET NEW.updated_at = CURRENT_TIMESTAMP;
END$$

DELIMITER ;
