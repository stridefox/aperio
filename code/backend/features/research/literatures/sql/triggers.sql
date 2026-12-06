USE aperio_research_catalog;

DELIMITER $$

CREATE TRIGGER author_entry_validate
BEFORE INSERT ON Authors
FOR EACH ROW
BEGIN
    SET NEW.created_on = CURRENT_TIMESTAMP;
    SET NEW.created_by = CURRENT_USER();
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
    IF (NEW.first_name IS NULL OR NEW.last_name IS NULL OR NEW.first_name = '' OR NEW.last_name = '') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Author first name and last name cannot be null or empty.';
    END IF;
    IF (validate_profession(NEW.profession) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid profession. Please provide a valid profession.';
    END IF;
END$$

CREATE TRIGGER author_update_validate
BEFORE UPDATE ON Authors
FOR EACH ROW
BEGIN
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
    IF (NEW.first_name IS NULL OR NEW.last_name IS NULL OR NEW.first_name = '' OR NEW.last_name = '') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Author first name and last name cannot be null or empty.';
    END IF;
    IF (validate_profession(NEW.profession) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid profession. Please provide a valid profession.';
    END IF;
    SET NEW.profession = LOWER(TRIM(NEW.profession));
END$$

CREATE TRIGGER literature_entry_validate
BEFORE INSERT ON Literature
FOR EACH ROW
BEGIN
    SET NEW.created_on = CURRENT_TIMESTAMP;
    SET NEW.created_by = CURRENT_USER();
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
    IF (NEW.title IS NULL OR NEW.title = '') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Literature title cannot be null or empty.';
    END IF;
    IF (validate_doi(NEW.doi) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid DOI format. Please provide a valid DOI.';
    END IF;
    IF (validate_source(NEW.source) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid source. Please provide a valid source or reformat.';
    END IF;
END$$

CREATE TRIGGER literature_update_validate
BEFORE UPDATE ON Literature
FOR EACH ROW
BEGIN
    SET NEW.updated_on = CURRENT_TIMESTAMP;
    SET NEW.updated_by = CURRENT_USER();
    IF (NEW.title IS NULL OR NEW.title = '') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Literature title cannot be null or empty.';
    END IF;
    IF (validate_doi(NEW.doi) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid DOI format. Please provide a valid DOI.';
    END IF;
    IF (validate_source(NEW.source) = FALSE) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid source. Please provide a valid source or reformat.';
    END IF;
END$$


DELIMITER ;