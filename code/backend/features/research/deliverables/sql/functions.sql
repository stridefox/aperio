-- features/research/deliverables/sql/functions.sql
-- SQL functions used only by the deliverables feature. Move a function to database/researchinfo/sql/functions/ once another feature needs it.
-- Status: placeholder - not implemented yet.


USE aperio_research_catalog;


DELIMITER $$


CREATE FUNCTION dates_in_correct_dir(start TIMESTAMP, end TIMESTAMP)
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Checks that deliverable due date is after or on start date."
BEGIN
    RETURN (end >= start);
END$$


CREATE FUNCTION validate_title(title VARCHAR(45))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Validate expriment title."
BEGIN
-- TODO: Add title validation function as needed
    RETURN TRUE;
END$$


DELIMITER ;