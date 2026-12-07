-- features/research/sql/procedures.sql
-- Stored procedures used only by the research feature. Move a procedure to database/researchinfo/sql/procedures/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

CREATE PROCEDURE validate_research(
  IN  title VARCHAR(50),
  IN start_on TIMESTAMP,
  IN expected_end_on TIMESTAMP, 
  IN actual_end_on TIMESTAMP,
  IN exclude_research_id INT
)
COMMENT "Checks if a project with similar title exists, checks if the start date and the expected end date are in correct direction."
BEGIN
    IF (title IS NULL or TRIM(title) = '') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = "Research title cannot be null or empty.";
    END IF;
    IF EXISTS (SELECT 1 FROM Research
               WHERE project_title = title
                 AND (exclude_research_id IS NULL OR research_id <> exclude_research_id)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = "Research title cannot be duplicate.";
    END IF;
    IF (expected_end_on IS NULL OR start_on IS NULL OR expected_end_on <= start_on) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = "Research timestamps incorrect.";
    END IF;
    IF (actual_end_on IS NOT NULL) THEN
        IF (actual_end_on <= start_on) THEN
             SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = "Research timestamps incorrect.";
        END IF;
    END IF;
END$$

DELIMITER ;