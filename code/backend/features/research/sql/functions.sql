-- features/research/sql/functions.sql
-- SQL functions used only by the research feature. Move a function to database/researchinfo/sql/functions/ once another feature needs it.
-- Status: placeholder - not implemented yet.


USE aperio_research_catalog;

DELIMITER $$

CREATE FUNCTION validate_title(title VARCHAR(45))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Validate expriment title."
BEGIN
-- TODO: Add title validation function as needed
    RETURN (title IS NOT NULL AND TRIM(title) <> '');
END$$

DELIMITER ;