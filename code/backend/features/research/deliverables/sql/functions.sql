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



DELIMITER ;