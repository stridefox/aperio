-- features/research/literatures/sql/procedures.sql
-- Stored procedures used only by the literatures feature. Move a procedure to database/researchinfo/sql/procedures/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

-- NOTE: authors should be added as new: 
-- 1) checks if author exists
-- 2a) if exists, use existing author_id in Attribution table
-- 2b) if not exists, prompt user for author information and add new author to Authors table
-- MUST BE CALLED FROM APPLICATION AS LIT TRIGGER DOES NOT HAVE AUTHOR INFO

CREATE PROCEDURE handle_attribution(IN literature_id VARCHAR(255), IN author_first_name VARCHAR(64), IN author_last_name VARCHAR(64), IN author_profession VARCHAR(64))
COMMENT "Feature: Research | Handle attribution for a literature entry."
BEGIN
    DECLARE v_author_id INT DEFAULT NULL;

    SELECT author_id INTO v_author_id FROM Authors
        WHERE first_name = author_first_name AND last_name = author_last_name
          AND profession = LOWER(TRIM(author_profession))
        LIMIT 1;

    IF v_author_id IS NULL THEN
        INSERT INTO Authors (first_name, last_name, profession, created_by)
            VALUES (author_first_name, author_last_name, author_profession, @aperio_user_id);
        SET v_author_id = LAST_INSERT_ID();
    END IF;

    INSERT INTO Attribution (literature_doi, author_id) VALUES (literature_id, v_author_id);
END$$


DELIMITER ;
