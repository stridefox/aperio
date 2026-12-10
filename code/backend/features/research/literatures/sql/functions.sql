-- features/research/literatures/sql/functions.sql
-- SQL functions used only by the literatures feature. Move a function to database/researchinfo/sql/functions/ once another feature needs it.

USE aperio_research_catalog;

DELIMITER $$

CREATE FUNCTION validate_profession(profession VARCHAR(64))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Validate author profession for Authors."
BEGIN
    RETURN profession IS NOT NULL AND LOWER(TRIM(profession)) IN ('professor', 'researcher', 'scientist', 'engineer', 'student', 'author', 'editor', 'medical practitioner', 'analyst', 'mental health professional', 'professor of practice', 'technical writer', 'archeologist', 'archivist', 'curator');

END$$

-- REGEX value sourced from regex101.com
CREATE FUNCTION validate_doi(doi varchar(255))
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Validate doi against REGEX for Literature."
BEGIN
    RETURN TRIM(doi) REGEXP '(10[.][0-9]{4,}[^\\s"\\/<>]*\/[^\\s"<>]+)';
END$$

-- validate source  REGEX // Source - https://stackoverflow.com/a/3809435
-- Posted by Daveo, modified by community. See post 'Timeline' for change history
-- Retrieved 2026-12-05, License - CC BY-SA 4.0

CREATE FUNCTION validate_source(source text)
RETURNS BOOLEAN
DETERMINISTIC NO SQL
COMMENT "Feature: Research | Validate as either URL or from list of valid sources: print journal, book, conference paper."
BEGIN
    RETURN TRIM(LOWER(source)) IN ('print journal', 'book', 'conference paper') OR TRIM(source) REGEXP '[-a-zA-Z0-9@:%._\\+~#=]{1,256}\\.[a-zA-Z0-9()]{1,6}\\b([-a-zA-Z0-9()@:%_\\+.~#?&//=]*)';
END$$
DELIMITER ; 