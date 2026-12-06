-- features/research/literatures/sql/procedures.sql
-- Stored procedures used only by the literatures feature. Move a procedure to database/researchinfo/sql/procedures/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

-- NOTE: authors should be added as new: 
-- 1) checks if author exists
-- 2a) if exists, use existing author_id in Attribution table
-- 2b) if not exists, prompt user for author information and add new author to Authors table
-- MUST BE CALLED FROM APPLICATION AS LIT TRIGGER DOES NOT HAVE AUTHOR INFO

CREATE PROCEDURE handle_attribution(IN literature_id INT, IN author_first_name VARCHAR(64), IN author_last_name VARCHAR(64), IN author_profession VARCHAR(64))
COMMENT "Feature: Research | Handle attribution for a literature entry."
BEGIN

IF EXISTS (SELECT 1 FROM AUTHORS WHERE first_name = author_first_name AND last_name = author_last_name AND profession = LOWER(TRIM(author_profession))) THEN

    DECLARE existing_author_id INT;
    SET existing_author_id = (SELECT author_id FROM AUTHORS WHERE first_name = author_first_name AND last_name = author_last_name AND profession = LOWER(TRIM(author_profession)));

    INSERT INTO ATTRIBUTION (literature_id, existing_author_id);

ELSE

    INSERT INTO AUTHORS (first_name, last_name, profession) VALUES (author_first_name, author_last_name, author_profession);
    DECLARE new_author_id INT;
    SET new_author_id = LAST_INSERT_ID();

    INSERT INTO ATTRIBUTION (literature_id, new_author_id);


END IF;


END$$


DELIMITER ;
